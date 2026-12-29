# Wiki Kiwi GitHub MCP Server

A read-only remote MCP server for `pulkit3489-crypto/youtube-shorts-pipeline`, designed for Gemini Apps Developer Mode.

## Tools exposed

- `repository_overview` — repository metadata and latest update.
- `list_repository_files` — list a repository directory.
- `read_repository_file` — read a text file.
- `list_recent_commits` — recent commit history.
- `list_pull_requests` — list open/closed pull requests.
- `search_repository_code` — search code in this repository.

There are deliberately no write, merge, delete, workflow-dispatch, or secret-reading tools.

## Security model

- Gemini authenticates to the MCP server using OAuth 2.1 with dynamic client registration.
- The user signs in with GitHub; the OAuth callback only accepts the configured `ALLOWED_GITHUB_LOGIN`.
- A separate GitHub fine-grained personal access token is used only for repository reads.
- Restrict that token to this one repository and grant only **Contents: Read-only**, **Metadata: Read-only**, and **Pull requests: Read-only**.
- Never commit OAuth credentials, the read token, cookie encryption key, or `.dev.vars`.

## Deployment documentation

Cloudflare-specific deployment configuration and setup instructions have been removed from this repository. The MCP server source code and all GitHub Actions workflow files are intentionally unchanged. No deployment or publishing action is performed by this documentation change.

## Development

Use the package scripts defined in `package.json` for the existing development and type-checking workflow. Do not add credentials to source files; provide required secrets through the secure environment supported by the deployment platform.
