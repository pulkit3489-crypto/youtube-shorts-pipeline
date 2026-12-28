import { env } from "cloudflare:workers";
import OAuthProvider from "@cloudflare/workers-oauth-provider";
import { McpServer } from "@modelcontextprotocol/server";
import { createMcpHandler, getMcpAuthContext } from "agents/mcp/server";
import { Octokit } from "octokit";
import { z } from "zod";
import { GitHubHandler } from "./github-handler";

type AuthProps = {
  login: string;
  name: string;
  email: string;
  accessToken: string;
};

function textResult(value: unknown) {
  return { content: [{ type: "text" as const, text: JSON.stringify(value, null, 2) }] };
}

function errorResult(error: unknown) {
  const message = error instanceof Error ? error.message : "Unknown GitHub API error";
  return { isError: true, content: [{ type: "text" as const, text: message.slice(0, 500) }] };
}

function getGitHubClient() {
  if (!env.GITHUB_READ_TOKEN) throw new Error("GITHUB_READ_TOKEN is not configured in Worker secrets.");
  return new Octokit({ auth: env.GITHUB_READ_TOKEN });
}

function getRepo() {
  return { owner: env.GITHUB_OWNER, repo: env.GITHUB_REPO };
}

function createServer() {
  const server = new McpServer({
    name: "Wiki Kiwi GitHub MCP",
    version: "1.0.0",
  });
  const auth = getMcpAuthContext()?.props as AuthProps | undefined;

  // Only the repository owner's GitHub account can discover or call tools.
  if (!auth || auth.login.toLowerCase() !== env.ALLOWED_GITHUB_LOGIN.toLowerCase()) {
    return server;
  }

  server.registerTool(
    "repository_overview",
    {
      description: "Read the configured Wiki Kiwi YouTube Shorts repository metadata, default branch, visibility, and latest update.",
    },
    async () => {
      try {
        const octokit = getGitHubClient();
        const { data } = await octokit.rest.repos.get(getRepo());
        return textResult({
          name: data.full_name,
          description: data.description,
          default_branch: data.default_branch,
          private: data.private,
          html_url: data.html_url,
          updated_at: data.updated_at,
          pushed_at: data.pushed_at,
        });
      } catch (error) { return errorResult(error); }
    },
  );

  server.registerTool(
    "list_repository_files",
    {
      description: "List files and folders in a repository directory. Use an empty path for the repository root.",
      inputSchema: z.object({
        path: z.string().default("").describe("Repository-relative directory path, e.g. scripts or src"),
      }),
    },
    async ({ path }) => {
      try {
        if (path.startsWith("/") || path.split("/").includes("..")) throw new Error("Path must stay inside the repository.");
        const { data } = await getGitHubClient().rest.repos.getContent({ ...getRepo(), path });
        if (!Array.isArray(data)) {
          return textResult({ type: "file", name: data.name, path: data.path, size: data.size, html_url: data.html_url });
        }
        return textResult(data.slice(0, 100).map((item) => ({
          name: item.name, path: item.path, type: item.type, size: item.size, html_url: item.html_url,
        })));
      } catch (error) { return errorResult(error); }
    },
  );

  server.registerTool(
    "read_repository_file",
    {
      description: "Read a UTF-8 text file from the configured repository. The path must be repository-relative.",
      inputSchema: z.object({
        path: z.string().min(1).describe("Repository-relative file path, e.g. scripts/generate_episode.py"),
      }),
    },
    async ({ path }) => {
      try {
        if (path.startsWith("/") || path.split("/").includes("..")) throw new Error("Path must stay inside the repository.");
        const { data } = await getGitHubClient().rest.repos.getContent({ ...getRepo(), path });
        if (Array.isArray(data) || data.type !== "file" || !("content" in data)) throw new Error("The requested path is not a readable file.");
        const decoded = new TextDecoder().decode(Uint8Array.from(atob(data.content.replace(/\s/g, "")), c => c.charCodeAt(0)));
        return { content: [{ type: "text" as const, text: decoded.slice(0, 90000) }] };
      } catch (error) { return errorResult(error); }
    },
  );

  server.registerTool(
    "list_recent_commits",
    {
      description: "List recent commits on the repository's default branch, including commit message, author, date, and URL.",
      inputSchema: z.object({ limit: z.number().int().min(1).max(20).default(10) }),
    },
    async ({ limit }) => {
      try {
        const { data } = await getGitHubClient().rest.repos.listCommits({ ...getRepo(), per_page: limit });
        return textResult(data.map((item) => ({
          sha: item.sha, message: item.commit.message, author: item.commit.author?.name,
          date: item.commit.author?.date, html_url: item.html_url,
        })));
      } catch (error) { return errorResult(error); }
    },
  );

  server.registerTool(
    "list_pull_requests",
    {
      description: "List pull requests for the configured repository. Read-only; no merge or write actions are available.",
      inputSchema: z.object({
        state: z.enum(["open", "closed", "all"]).default("open"),
        limit: z.number().int().min(1).max(20).default(10),
      }),
    },
    async ({ state, limit }) => {
      try {
        const { data } = await getGitHubClient().rest.pulls.list({ ...getRepo(), state, per_page: limit, sort: "updated", direction: "desc" });
        return textResult(data.map((item) => ({
          number: item.number, title: item.title, state: item.state, draft: item.draft,
          head: item.head.ref, base: item.base.ref, updated_at: item.updated_at, html_url: item.html_url,
        })));
      } catch (error) { return errorResult(error); }
    },
  );

  server.registerTool(
    "search_repository_code",
    {
      description: "Search code in the configured repository. Returns matching file paths, snippets when available, and GitHub links.",
      inputSchema: z.object({
        query: z.string().min(1).max(200).describe("A short code term or phrase to search for"),
      }),
    },
    async ({ query }) => {
      try {
        const { data } = await getGitHubClient().rest.search.code({
          q: `${query} repo:${env.GITHUB_OWNER}/${env.GITHUB_REPO}`,
          per_page: 10,
        });
        return textResult(data.items.map((item) => ({
          name: item.name, path: item.path, html_url: item.html_url,
          repository: item.repository.full_name,
        })));
      } catch (error) { return errorResult(error); }
    },
  );

  return server;
}

const mcpHandler = createMcpHandler(createServer);
const apiHandler = {
  fetch(request: Request, bindings: Env, ctx: ExecutionContext) {
    return mcpHandler(request, bindings, ctx);
  },
} satisfies ExportedHandler<Env>;

export default new OAuthProvider<Env>({
  apiHandler,
  apiRoute: "/mcp",
  authorizeEndpoint: "/authorize",
  clientRegistrationEndpoint: "/register",
  defaultHandler: GitHubHandler as any,
  tokenEndpoint: "/token",
  resourceMetadata: { resource: env.MCP_RESOURCE },
});
