import { env } from "cloudflare:workers";
import type { AuthRequest, OAuthHelpers } from "@cloudflare/workers-oauth-provider";
import { Hono } from "hono";
import { Octokit } from "octokit";
import { fetchUpstreamAuthToken, getUpstreamAuthorizeUrl, type Props } from "./utils";
import {
  addApprovedClient, bindStateToSession, createOAuthState, generateCSRFProtection,
  isClientApproved, OAuthError, renderApprovalDialog, validateCSRFToken, validateOAuthState,
} from "./workers-oauth-utils";

const app = new Hono<{ Bindings: Env & { OAUTH_PROVIDER: OAuthHelpers } }>();

app.get("/authorize", async (c) => {
  const oauthReqInfo = await c.env.OAUTH_PROVIDER.parseAuthRequest(c.req.raw);
  const { clientId } = oauthReqInfo;
  if (!clientId) return c.text("Invalid OAuth request", 400);

  if (await isClientApproved(c.req.raw, clientId, env.COOKIE_ENCRYPTION_KEY)) {
    const { stateToken } = await createOAuthState(oauthReqInfo, c.env.OAUTH_KV);
    const { setCookie } = await bindStateToSession(stateToken);
    const headers = new Headers();
    headers.append("Set-Cookie", setCookie);
    return redirectToGitHub(c.req.raw, stateToken, headers);
  }

  const { token: csrfToken, setCookie } = generateCSRFProtection();
  return renderApprovalDialog(c.req.raw, {
    client: await c.env.OAUTH_PROVIDER.lookupClient(clientId),
    csrfToken,
    server: {
      description: "Read-only access to the Wiki Kiwi YouTube Shorts GitHub repository.",
      name: "Wiki Kiwi GitHub MCP",
    },
    setCookie,
    state: { oauthReqInfo },
  });
});

app.post("/authorize", async (c) => {
  try {
    const formData = await c.req.raw.formData();
    validateCSRFToken(formData, c.req.raw);
    const encodedState = formData.get("state");
    if (!encodedState || typeof encodedState !== "string") return c.text("Missing OAuth state", 400);

    let state: { oauthReqInfo?: AuthRequest };
    try { state = JSON.parse(atob(encodedState)); }
    catch { return c.text("Invalid OAuth state", 400); }
    if (!state.oauthReqInfo?.clientId) return c.text("Invalid OAuth request", 400);

    const approvedCookie = await addApprovedClient(c.req.raw, state.oauthReqInfo.clientId, c.env.COOKIE_ENCRYPTION_KEY);
    const { stateToken } = await createOAuthState(state.oauthReqInfo, c.env.OAUTH_KV);
    const { setCookie } = await bindStateToSession(stateToken);
    const headers = new Headers();
    headers.append("Set-Cookie", approvedCookie);
    headers.append("Set-Cookie", setCookie);
    return redirectToGitHub(c.req.raw, stateToken, headers);
  } catch (error) {
    if (error instanceof OAuthError) return error.toResponse();
    return c.text("Authorization failed", 500);
  }
});

function redirectToGitHub(request: Request, stateToken: string, extraHeaders: Headers = new Headers()) {
  const headers = new Headers(extraHeaders);
  headers.set("Location", getUpstreamAuthorizeUrl({
        client_id: env.GITHUB_CLIENT_ID,
        redirect_uri: new URL("/callback", request.url).href,
        scope: "read:user",
        state: stateToken,
        upstream_url: "https://github.com/login/oauth/authorize",
      }));
  return new Response(null, { status: 302, headers });
}

app.get("/callback", async (c) => {
  let oauthReqInfo: AuthRequest;
  let clearSessionCookie: string;
  try {
    const result = await validateOAuthState(c.req.raw, c.env.OAUTH_KV);
    oauthReqInfo = result.oauthReqInfo;
    clearSessionCookie = result.clearCookie;
  } catch (error) {
    if (error instanceof OAuthError) return error.toResponse();
    return c.text("OAuth state validation failed", 400);
  }
  if (!oauthReqInfo.clientId) return c.text("Invalid OAuth client", 400);

  const [accessToken, errorResponse] = await fetchUpstreamAuthToken({
    client_id: c.env.GITHUB_CLIENT_ID,
    client_secret: c.env.GITHUB_CLIENT_SECRET,
    code: c.req.query("code"),
    redirect_uri: new URL("/callback", c.req.url).href,
    upstream_url: "https://github.com/login/oauth/access_token",
  });
  if (errorResponse) return errorResponse;

  const user = await new Octokit({ auth: accessToken }).rest.users.getAuthenticated();
  const { login, name, email } = user.data;
  if (login.toLowerCase() !== env.ALLOWED_GITHUB_LOGIN.toLowerCase()) {
    return c.text("This GitHub account is not allowed to access this MCP server.", 403);
  }

  const { redirectTo } = await c.env.OAUTH_PROVIDER.completeAuthorization({
    metadata: { label: name || login },
    props: { accessToken, email, login, name: name || login } as Props,
    request: oauthReqInfo,
    scope: oauthReqInfo.scope,
    userId: login,
  });
  const headers = new Headers({ Location: redirectTo });
  headers.set("Set-Cookie", clearSessionCookie);
  return new Response(null, { status: 302, headers });
});

export { app as GitHubHandler };
