# MCP Server Types & Transport Architecture

Reference guide for choosing, configuring, and troubleshooting MCP server transports in Google Antigravity IDE. See also the [MCP Integration Guide](../SKILL.md), [Authentication & Secret Hygiene](./authentication.md), and [Using MCP Tools](./tool-usage.md).

---

## 1. Overview of Antigravity MCP Transports

Antigravity registers MCP servers under a top-level `"mcpServers"` map in:
- **Global configuration:** `~/.gemini/config/mcp_config.json` (active across all sessions)
- **Plugin configuration:** `plugins/<plugin_name>/mcp_config.json` (active when the parent plugin is enabled, e.g., `.agents/plugins/<plugin_name>/mcp_config.json`)

Antigravity natively supports **two** MCP transports:
1. **Stdio** — local child processes communicating over `stdin`/`stdout`.
2. **Streamable HTTP** — remote HTTP(S) services implementing MCP specification `2025-03-26` (typically served at /mcp).

> [!IMPORTANT]
> The legacy HTTP+SSE transport (MCP spec `2024-11-05`) and custom socket protocols are **not supported natively** in `mcp_config.json`. Antigravity infers transport directly from `"command"` (Stdio) or `"url"` (Streamable HTTP) without transport type fields or custom HTTP header blocks.

---

## 2. Stdio Transport (Local Process)

### 2.1 Configuration Schema
Inside `"mcpServers"`, a Stdio server entry defines:
- **`command`** (string, required): Executable to spawn (e.g., `node`, `python`, `npx`, `uv`, or a compiled binary).
- **`args`** (array of strings, optional): Command-line arguments passed to the executable.
- **`env`** (object, optional): Environment variables injected into the child process.

For plugin-packaged servers, Antigravity also provides `PLUGIN_ROOT` (the plugin directory) and `PLUGIN_DATA` (the plugin's persistent data directory for installed plugins) as environment variables.

### 2.2 Process Lifecycle
1. Antigravity's Language Server spawns `command` with `args` and `env` when initializing active configs/plugins.
2. Client and server exchange JSON-RPC 2.0 messages line-by-line over `stdin` and `stdout`.
3. Diagnostics and application logs go to `stderr` so `stdout` carries strictly valid JSON-RPC frames.
4. Antigravity terminates the child process cleanly when the session ends or configuration reloads.

### 2.3 Stdio Examples
See [stdio-server.json](../examples/stdio-server.json) for complete configurations.

**Local NPM Server:**
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/workspace"]
    }
  }
}
```

**Plugin-Bundled Node.js Server (`${PLUGIN_ROOT}` / `${PLUGIN_DATA}`):**
```json
{
  "mcpServers": {
    "plugin-database": {
      "command": "node",
      "args": ["${PLUGIN_ROOT}/servers/db-server.js", "--config", "${PLUGIN_ROOT}/config/db.json"],
      "env": {
        "PLUGIN_DATA_DIR": "${PLUGIN_DATA}",
        "DB_READONLY": "true"
      }
    }
  }
}
```

**Python Server with Unbuffered I/O:**
```json
{
  "mcpServers": {
    "python-analyzer": {
      "command": "python",
      "args": ["-m", "my_mcp_server"],
      "env": {
        "PYTHONUNBUFFERED": "1",
        "LOG_LEVEL": "info"
      }
    }
  }
}
```

### 2.4 Stdio Best Practices & Troubleshooting
- **Keep `stdout` pure:** Write all debug logs to `stderr` (`console.error` in Node.js, `sys.stderr.write` or `logging` to `sys.stderr` in Python). Any non-JSON text on `stdout` breaks message framing.
- **Explicit runtimes:** Always invoke scripts via `"command": "node"` or `"command": "python"` rather than relying on shell file associations across Windows/macOS/Linux.
- **Verify `PATH`:** Test running the exact `command` and `args` directly in a terminal.
- **Inspect status:** Open **Additional Options (...) > MCP Servers** in Antigravity to verify whether the server started and exposed its tools.

---

## 3. Streamable HTTP Transport (Remote Service)

### 3.1 Configuration Schema
Inside `"mcpServers"`, a Streamable HTTP server entry defines:
- **`url`** (string, required): HTTP(S) URL of the remote MCP endpoint (typically ending in /mcp).
- **`serverUrl`** (string, legacy alias): Accepted as a backward-compatible alias for `url`; prefer `url` for all new configurations.

### 3.2 Connection Lifecycle
1. Antigravity sends JSON-RPC requests via HTTP `POST` to the configured /mcp endpoint per the MCP `2025-03-26` Streamable HTTP specification.
2. The server responds with `application/json` for single-response calls or `text/event-stream` for streamed responses and notifications on the same /mcp route.
3. Session state (when used by the remote server) is coordinated via standard `Mcp-Session-Id` response/request headers handled at the protocol layer.

### 3.3 Streamable HTTP Examples
See [http-server.json](../examples/http-server.json) for full examples.

```json
{
  "mcpServers": {
    "remote-service": {
      "url": "https://mcp.mycompany.com/mcp"
    },
    "local-dev-http": {
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

### 3.4 Troubleshooting Streamable HTTP
- **Endpoint path mismatch:** Confirm the URL points to /mcp (Streamable HTTP) rather than `/sse` (legacy HTTP+SSE).
- **TLS & corporate proxies:** Ensure HTTPS certificates are valid and trusted by the OS trust store; check proxy environment variables if corporate egress intercepts HTTPS.
- **Auth or custom headers needed:** Because `mcp_config.json` Streamable HTTP entries accept `url` without custom header maps, use the `mcp-remote` Stdio bridge pattern below whenever a remote endpoint requires OAuth browser flows or custom Bearer/API-key headers.

---

## 4. Legacy HTTP+SSE & Custom Protocols (Stdio Bridge Pattern)

Antigravity does **not** natively support legacy HTTP+SSE (MCP spec `2024-11-05`) or custom raw socket transports in `mcp_config.json`.

### 4.1 Bridging Legacy SSE Servers with `mcp-remote`
For a remote server that only exposes a legacy `/sse` endpoint (or requires OAuth / custom request headers), wrap it with `mcp-remote` as a **Stdio** server—see [sse-server.json](../examples/sse-server.json):

```json
{
  "mcpServers": {
    "legacy-sse-bridge": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://mcp.example.com/sse",
        "--transport",
        "sse-only"
      ]
    }
  }
}
```

### 4.2 Bridging Custom Backends (mTLS, Signed Requests, Legacy Sockets)
When integrating a backend that uses mutual TLS, proprietary binary/socket framing, or per-request HMAC/JWT signing, bundle a lightweight local Stdio MCP server in Node.js or Python (using `${PLUGIN_ROOT}`) that speaks standard MCP JSON-RPC over `stdin`/`stdout` to Antigravity and handles the custom transport internally.

---

## 5. Transport Comparison Matrix

| Aspect | Stdio | Streamable HTTP | `mcp-remote` (Stdio Bridge) |
| :--- | :--- | :--- | :--- |
| **Config Keys** | `command`, `args`, `env` | `url` (or legacy `serverUrl`) | `command: "npx"`, `args`, `env` |
| **Endpoint / Target** | Local binary or script | Remote `https://.../mcp` | Remote `/sse` or OAuth-protected /mcp |
| **Direction** | Bidirectional `stdin`/`stdout` | HTTP `POST` / streamed `GET` on /mcp | Local `stdin`/`stdout` -> remote HTTP(S) |
| **Credentials / Auth** | `"env"` & inherited host env | Server-side / network auth | Browser OAuth cache or `--header` flags |
| **Best Use Case** | Local tools, DBs, plugin servers | Modern remote MCP SaaS & APIs | Legacy SSE endpoints & OAuth/header APIs |

---

## 6. Migration & Multi-Server Configurations

### 6.1 Migrating from Legacy `/sse` to Streamable HTTP
1. Check whether the remote provider already exposes a Streamable HTTP /mcp route and update `"url"` from `/sse` to /mcp.
2. If the remote provider only offers `/sse` (or requires OAuth/Bearer headers), replace the direct URL entry with a `"command": "npx"` `mcp-remote` Stdio bridge entry as shown in [sse-server.json](../examples/sse-server.json).
3. Verify connection and discovered tools in **Additional Options (...) > MCP Servers**.

### 6.2 Combining Transports in One `mcp_config.json`
```json
{
  "mcpServers": {
    "local-sqlite": {
      "command": "sqlite-mcp-server",
      "args": ["./app.db"],
      "env": { "DB_READONLY": "true" }
    },
    "team-knowledge": {
      "url": "https://mcp.internal.example.com/mcp"
    },
    "legacy-issue-tracker": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://tracker.example.com/sse"]
    }
  }
}
```

---

## 7. Security Considerations

- **Stdio isolation:** Restrict filesystem server arguments to specific workspace directories, validate user-supplied paths, and pass only the minimal environment variables required.
- **Transport encryption:** Always use `https://` for remote Streamable HTTP and `mcp-remote` endpoints; reserve unencrypted `http://` strictly for `localhost` / `127.0.0.1` local development.
- **Secret hygiene:** Never commit API tokens, passwords, or private keys into shared `mcp_config.json` files—see [Authentication & Secret Hygiene](./authentication.md).
