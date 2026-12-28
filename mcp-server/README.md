# Wiki Kiwi GitHub MCP Server

A read-only remote MCP server for `pulkit3489-crypto/youtube-shorts-pipeline`, hosted on Cloudflare Workers and designed for Gemini Apps Developer Mode.

## Tools exposed

- `repository_overview` — repository metadata and latest update.
- `list_repository_files` — list a repository directory.
- `read_repository_file` — read a text file.
- `list_recent_commits` — recent commit history.
- `list_pull_requests` — list open/closed pull requests.
- `search_repository_code` — search code in this repository.

There are deliberately no write, merge, delete, workflow-dispatch, or secret-reading tools.

## Security model

- Gemini authenticates to this MCP server using OAuth 2.1 with dynamic client registration.
- The user signs in with GitHub; the OAuth callback only accepts the configured `ALLOWED_GITHUB_LOGIN`.
- A separate GitHub fine-grained personal access token is stored as a Cloudflare Worker secret and is used only for repository reads.
- Restrict that token to this one repository and grant only **Contents: Read-only**, **Metadata: Read-only**, and **Pull requests: Read-only**.
- Never commit OAuth credentials, the read token, cookie encryption key, or `.dev.vars`.

## Deploy with Cloudflare dashboard (no local setup required)

1. Sign in at https://dash.cloudflare.com/ and open **Workers & Pages**.
2. Create a KV namespace named `WIKI_KIWI_MCP_OAUTH`.
3. Copy its namespace ID and replace `REPLACE_WITH_CLOUDFLARE_KV_NAMESPACE_ID` in `wrangler.jsonc`.
4. Connect this GitHub repository to a new Worker. Set the root directory to `mcp-server`, build command to `npm install`, and deploy command to `npm run deploy`.
5. Use the Worker name `wiki-kiwi-github-mcp`. After Cloudflare assigns the `workers.dev` hostname, update `MCP_RESOURCE` in `wrangler.jsonc` to the exact endpoint: `https://YOUR-WORKER.YOUR-SUBDOMAIN.workers.dev/mcp`.
6. In Worker **Settings → Variables and Secrets**, add these as secrets:
   - `GITHUB_CLIENT_ID`
   - `GITHUB_CLIENT_SECRET`
   - `GITHUB_READ_TOKEN`
   - `COOKIE_ENCRYPTION_KEY` (generate a random secret of at least 32 bytes)
7. Create a GitHub OAuth App at https://github.com/settings/developers. Set its Homepage URL to `https://YOUR-WORKER.YOUR-SUBDOMAIN.workers.dev` and Authorization callback URL to `https://YOUR-WORKER.YOUR-SUBDOMAIN.workers.dev/callback`. Save its Client ID and Client Secret as the first two Worker secrets above.
8. Create a fine-grained GitHub token at https://github.com/settings/personal-access-tokens/new. Select only `youtube-shorts-pipeline`, set repository permissions to **Contents: Read-only**, **Metadata: Read-only**, and **Pull requests: Read-only**, then save it as `GITHUB_READ_TOKEN`.
9. Set `COOKIE_ENCRYPTION_KEY` to a newly generated random value. Do not share it in chat or commit it.
10. Redeploy the Worker after setting variables/secrets.

## Connect Gemini Apps Developer Mode

1. Open https://gemini.google.com/devmode.
2. Choose **+ Create new** → **Connect to an MCP server**.
3. Enter the Worker endpoint ending in `/mcp`.
4. In Authentication, choose **Dynamic Client Registration** if prompted.
5. Complete the GitHub sign-in and consent screen. Only the GitHub account configured in `ALLOWED_GITHUB_LOGIN` is accepted.
6. Confirm the six read-only tools appear, then test `repository_overview`.

## Important deployment notes

- Replace the KV namespace placeholder and `MCP_RESOURCE` with real Cloudflare values before deploying.
- Keep `GITHUB_OWNER`, `GITHUB_REPO`, and `ALLOWED_GITHUB_LOGIN` aligned with your repository and GitHub login.
- The OAuth GitHub App is used for identity only (`read:user`). The fine-grained read token is separate and must remain read-only.
- The MCP endpoint speaks Streamable HTTP at `/mcp`; opening that URL in a normal browser is not a meaningful health check. Use Gemini Developer Mode or MCP Inspector.
- Cloudflare Workers and GitHub may impose free-tier/API limits. The server does not run your video pipeline or consume Gemini API credits.
