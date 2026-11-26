# MCP Authentication & Secret Hygiene

Guide to securing MCP server connections in Google Antigravity IDE (`~/.gemini/config/mcp_config.json` and `plugins/<name>/mcp_config.json`). See also [MCP Integration Guide](../SKILL.md), [Server Types](./server-types.md), and [Using MCP Tools](./tool-usage.md).

---

## 1. Overview: Authentication in Antigravity MCP

Antigravity supports two native transports in `mcp_config.json`:
- **Stdio (`command`, `args`, `env`):** Local child processes receive credentials via `"env"` or inherited host environment variables.
- **Streamable HTTP (`url`):** Connects directly to remote /mcp endpoints (or via the `serverUrl` legacy alias) without an inline HTTP header map in `mcp_config.json`.

When a remote MCP endpoint requires **OAuth 2.0**, **Bearer tokens**, **API keys**, **mTLS**, or **dynamic request signing (JWT/HMAC)**, use one of two clean Antigravity patterns:
1. **`mcp-remote` Stdio Bridge:** Handles browser OAuth 2.0 consent/token caching or passes `--header` arguments using environment variables.
2. **Local Stdio Auth Wrapper:** A plugin-bundled Node.js or Python Stdio server (`${PLUGIN_ROOT}`, `${PLUGIN_DATA}`) that signs requests or attaches client TLS certificates before calling the upstream service.

---

## 2. Environment Variable Authentication (Stdio)

### 2.1 Passing Credentials Safely
Pass non-secret settings in `"env"` and inherit sensitive tokens from the user's host shell environment or OS secret store.

```json
{
  "mcpServers": {
    "database": {
      "command": "python",
      "args": ["-m", "mcp_server_db"],
      "env": {
        "PYTHONUNBUFFERED": "1",
        "DATABASE_URL": "${DATABASE_URL}",
        "DB_READONLY": "true"
      }
    }
  }
}
```

Users export credentials in their shell session or secret manager before launching Antigravity:
```bash
export DATABASE_URL="postgresql://user:secret@db.internal:5432/app"
```

### 2.2 Documenting Required Variables for Plugin Users
Always include a setup checklist in your plugin `README.md`:

```markdown
## Setup

### Required Environment Variables
Set these environment variables before enabling the plugin:
- `SERVICE_API_TOKEN`: Personal or service API token

### Obtaining Tokens
1. Open your service account settings -> API Tokens.
2. Generate a least-privilege token with read-only or scoped write permissions.
3. Export `SERVICE_API_TOKEN` in your shell profile or OS environment settings (never commit tokens to Git).
```

---

## 3. OAuth 2.0 & Custom Headers via `mcp-remote` Bridge

For remote Streamable HTTP (/mcp) or legacy HTTP+SSE (`/sse`) servers requiring interactive OAuth 2.0 or custom `Authorization` / `X-API-Key` headers, run `mcp-remote` as a local Stdio server—see [sse-server.json](../examples/sse-server.json).

### 3.1 Browser OAuth 2.0 Flow
```json
{
  "mcpServers": {
    "cloud-saas-oauth": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://mcp.example.com/mcp"
      ]
    }
  }
}
```
When Antigravity starts the bridge, `mcp-remote` opens the browser for OAuth 2.0 consent (when required by the server), caches tokens locally on the workstation, and refreshes them automatically.

### 3.2 Bearer Tokens & API Keys via `mcp-remote`
Pass tokens through environment variables rather than hardcoding secrets into `mcp_config.json`:

```json
{
  "mcpServers": {
    "authenticated-remote": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://api.example.com/mcp",
        "--header",
        "Authorization:${AUTH_HEADER}"
      ],
      "env": {
        "AUTH_HEADER": "Bearer ${API_TOKEN}"
      }
    }
  }
}
```

---

## 4. Advanced Auth via Local Stdio Wrapper (mTLS, Dynamic JWT, HMAC)

Enterprise backends requiring client certificates, short-lived JWT assertions, or per-request HMAC signatures should be wrapped inside a local Stdio MCP server bundled in `plugins/<plugin_name>/`.

### 4.1 Mutual TLS (mTLS) Wrapper
```json
{
  "mcpServers": {
    "mtls-enterprise-api": {
      "command": "node",
      "args": [
        "${PLUGIN_ROOT}/servers/mtls-proxy.js"
      ],
      "env": {
        "UPSTREAM_URL": "https://secure.internal.example.com/mcp",
        "CLIENT_CERT_PATH": "${CLIENT_CERT_PATH}",
        "CLIENT_KEY_PATH": "${CLIENT_KEY_PATH}",
        "PLUGIN_DATA_DIR": "${PLUGIN_DATA}"
      }
    }
  }
}
```

### 4.2 Dynamic JWT & HMAC Signing Inside a Stdio Proxy
Instead of external header-injection scripts, generate short-lived JWTs or HMAC-SHA256 signatures directly inside your local Stdio server's HTTP client before dispatching upstream requests:

```typescript
import crypto from "node:crypto";

export function buildSignedHeaders(apiKey: string, secretKey: string): Record<string, string> {
  const timestamp = new Date().toISOString();
  const signature = crypto
    .createHmac("sha256", secretKey)
    .update(timestamp)
    .digest("hex");

  return {
    "X-API-Key": apiKey,
    "X-Timestamp": timestamp,
    "X-Signature": signature,
  };
}
```

---

## 5. Multi-Tenancy Patterns

- **Tenant-scoped Streamable HTTP URL:** Point each workspace or user configuration at a tenant-specific endpoint:
  ```json
  {
    "mcpServers": {
      "tenant-service": {
        "url": "https://acme.api.example.com/mcp"
      }
    }
  }
  ```
- **Tenant selection via Stdio `env`:** Pass `WORKSPACE_ID` or `TENANT_ID` into a local Stdio server or `mcp-remote` `--header` argument sourced from the user's environment.

---

## 6. Security Best Practices

### DO
- Store secrets in host environment variables, `.env` files excluded via `.gitignore`, or an OS keychain.
- Use `https://` for all remote endpoints (use `http://` only for `localhost` / `127.0.0.1`).
- Scope API tokens and OAuth permissions to the minimum required actions.
- Rotate credentials regularly and use separate tokens for development and production.
- Document every required environment variable and OAuth scope in your plugin README.

### DON'T
- Never hardcode API keys, passwords, or Bearer tokens in `mcp_config.json` or `plugins/<name>/mcp_config.json`.
- Never commit `.env` files, client private keys, or token caches to Git.
- Never print `Authorization` headers, tokens, or connection strings with embedded passwords to `stdout` or `stderr`.

---

## 7. Troubleshooting Authentication

1. **Check Antigravity UI Status:** Open **Additional Options (...) > MCP Servers** to confirm whether the server connected or failed initialization.
2. **Diagnose HTTP 401 / 403 Responses:**
   - Verify the remote Streamable HTTP endpoint directly using `curl` with required Streamable HTTP accept headers:
     ```bash
     curl -i -X POST https://api.example.com/mcp \
       -H "Content-Type: application/json" \
       -H "Accept: application/json, text/event-stream" \
       -H "Authorization: Bearer $API_TOKEN" \
       -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}'
     ```
   - Confirm `401` (invalid/expired token or missing `Bearer ` prefix) vs `403` (valid token lacking workspace or scope permissions).
3. **Debug Stdio / `mcp-remote` Locally:**
   - Run the exact `command` and `args` from a terminal with your environment variables exported to read `stderr` auth logs directly.
   - If OAuth scopes changed on a `mcp-remote` server, clear the cached `mcp-remote` auth directory (typically `~/.mcp-auth`) and re-authorize.
