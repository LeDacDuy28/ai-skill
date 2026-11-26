---
name: mcp-integration
description: >-
  Model Context Protocol (MCP) engineering and server integration skill for Google Antigravity IDE. Guides configuring, building, testing, and debugging Stdio and Streamable HTTP (/mcp) MCP servers across Node.js/TypeScript and Python, bridging legacy HTTP+SSE endpoints via mcp-remote, packaging plugin MCP servers in plugins/<name>/mcp_config.json, and inspecting tools in Additional Options (...) > MCP Servers. Activate when asked to add or configure an MCP server, build custom MCP tools, integrate external APIs via MCP, debug MCP connection failures, or edit mcp_config.json.
---

# MCP Integration Guide for Google Antigravity IDE

The Model Context Protocol (MCP) is an open standard enabling secure, bidirectional integrations between Google Antigravity agents and external tools, databases, filesystems, and enterprise APIs.

---

## 1. Antigravity MCP Configuration Architecture

In Google Antigravity, MCP servers are registered in `mcp_config.json` inside a top-level `"mcpServers"` map.

### 1.1 File Locations & Scopes
1. **Global Configuration:** `~/.gemini/config/mcp_config.json` (active across all workspaces and sessions).
2. **Plugin Configuration:** `plugins/<plugin_name>/mcp_config.json` (active when the parent plugin is enabled; place under `.agents/plugins/<plugin_name>/` for project-scoped VCS sharing or `~/.gemini/config/plugins/<plugin_name>/` globally, alongside `plugin.json`).

### 1.2 Configuration Schema

Antigravity natively supports two transports: **Stdio** (local child processes) and **Streamable HTTP** (remote services implementing MCP spec `2025-03-26`).

> [!IMPORTANT]
> The legacy HTTP+SSE transport (MCP spec `2024-11-05`) is **not supported natively** in Antigravity. Point `url` at the server's Streamable HTTP endpoint (typically /mcp rather than `/sse`). For remote servers that only speak legacy SSE—or require OAuth flows or custom HTTP headers—run a Stdio bridge such as `mcp-remote` (`npx -y mcp-remote <url>`) instead.

```json
{
  "mcpServers": {
    "sqlite-helper": {
      "command": "sqlite-mcp-server",
      "args": ["/path/to/database.db"],
      "env": {
        "DB_READONLY": "true"
      }
    },
    "plugin-service": {
      "command": "node",
      "args": ["${PLUGIN_ROOT}/servers/index.js"],
      "env": {
        "PLUGIN_DATA_DIR": "${PLUGIN_DATA}"
      }
    },
    "remote-service": {
      "url": "https://mcp.mycompany.com/mcp"
    }
  }
}
```

- **Stdio fields:** `command` (string, required), `args` (array of strings, optional), `env` (object of string key-value pairs, optional). Plugin-bundled MCP servers also receive `PLUGIN_ROOT` (plugin directory) and `PLUGIN_DATA` (persistent plugin data directory for installed plugins) as environment variables.
- **Streamable HTTP fields:** `url` (string, required; HTTP(S) URL of the /mcp endpoint). The legacy key `serverUrl` is also accepted as an alias for `url`.

> [!NOTE]
> Inspect connected MCP servers and their discovered tools in the Antigravity UI via **Additional Options (...) > MCP Servers**.

### 1.3 Examples & Reference Guides
- **Configuration Examples:**
  - [Stdio Server Examples](./examples/stdio-server.json) (`npx`, plugin `${PLUGIN_ROOT}` / `${PLUGIN_DATA}`, Python `PYTHONUNBUFFERED=1`)
  - [Streamable HTTP Server Examples](./examples/http-server.json) (`url` targeting /mcp)
  - [Legacy HTTP+SSE via `mcp-remote` Stdio Bridge](./examples/sse-server.json)
- **Deep-Dive References:**
  - [Server Types & Transport Architecture](./references/server-types.md)
  - [Authentication & Secret Hygiene](./references/authentication.md)
  - [Using MCP Tools in Antigravity Skills & Plugins](./references/tool-usage.md)

---

## 2. Server Transport Comparison

| Transport | Config Keys | Execution Model | Ideal Use Case |
| :--- | :--- | :--- | :--- |
| **Stdio** | `command`, `args`, `env` | Local process spawned by Language Server over `stdin`/`stdout` | Local CLIs, databases, filesystems, plugin-bundled servers, and `mcp-remote` / auth-wrapper bridges |
| **Streamable HTTP** | `url` (legacy alias `serverUrl`) | Remote HTTP(S) endpoint (/mcp, MCP spec `2025-03-26`) | Cloud SaaS, internal microservices, stateless or sessionful HTTP MCP endpoints |
| **Legacy HTTP+SSE** *(unsupported natively)* | Bridge via Stdio `command: "npx"` | Local `mcp-remote` Stdio proxy to remote `/sse` or OAuth endpoint | Legacy SSE-only servers or remote services requiring browser OAuth / custom request headers |

---

## 3. Developing Custom MCP Servers

### 3.1 Python (`FastMCP`)
Log diagnostics strictly to `sys.stderr` when running over `stdio` so JSON-RPC frames on `stdout` stay clean.

```python
import sys
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("DataExplorer")

@mcp.tool()
def calculate_metrics(values: list[float], metric: str = "mean") -> float:
    """Calculate summary statistics on numerical arrays."""
    if not values:
        raise ValueError("values must not be empty")
    if metric == "mean":
        return sum(values) / len(values)
    if metric == "max":
        return max(values)
    raise ValueError(f"Unknown metric: {metric}")

@mcp.resource("config://app")
def get_config() -> str:
    """Provide static app configuration as an MCP resource."""
    return "environment=production\nversion=2.4.0"

if __name__ == "__main__":
    print("Starting DataExplorer MCP server", file=sys.stderr)
    # Local Stdio mode (for command/args in mcp_config.json):
    mcp.run(transport="stdio")
    # Or remote Streamable HTTP mode (exposes /mcp endpoint for "url"):
    # mcp.run(transport="streamable-http")
```

### 3.2 TypeScript (`@modelcontextprotocol/sdk`)

**Local Stdio Server:**
```typescript
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({ name: "my-tool", version: "1.0.0" });

server.tool(
  "fetch_status",
  "Check remote cluster status",
  { clusterId: z.string() },
  async ({ clusterId }) => ({
    content: [{ type: "text", text: JSON.stringify({ cluster: clusterId, status: "HEALTHY" }) }],
  })
);

const transport = new StdioServerTransport();
await server.connect(transport);
```

**Remote Streamable HTTP Server (/mcp):**
```typescript
import express from "express";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StreamableHTTPServerTransport } from "@modelcontextprotocol/sdk/server/streamableHttp.js";

const app = express();
app.use(express.json());

app.post("/mcp", async (req, res) => {
  const server = new McpServer({ name: "remote-tool", version: "1.0.0" });
  const transport = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined });
  res.on("close", () => {
    transport.close();
    server.close();
  });
  await server.connect(transport);
  await transport.handleRequest(req, res, req.body);
});

app.listen(8000);
```

---

## 4. How Antigravity Uses MCP & Diagnostics

Once configured and connected, Antigravity performs three steps automatically:
1. **Tool Discovery:** Queries the server for its available tools.
2. **Tool Injection:** Adds discovered tools to the agent's toolset and system prompt (auto-namespacing plugin tools if needed to avoid collisions).
3. **Execution:** Routes agent tool calls through the Language Server to the MCP server and returns structured results.

### Troubleshooting Checklist
1. **Inspect UI Status:** Open **Additional Options (...) > MCP Servers** to verify connection health and inspect discovered tool schemas.
2. **Stdio Startup Failures:** Test the exact `command` and `args` in your terminal, verify binaries (`node`, `python`, `npx`, `uv`) exist on `PATH`, set `PYTHONUNBUFFERED=1` for Python servers, and confirm zero non-JSON output is written to `stdout` (log only via `console.error` or `sys.stderr`).
3. **Streamable HTTP Connection Errors:** Verify `url` targets the /mcp Streamable HTTP endpoint (not `/sse`), validate TLS certificates, and switch to a `mcp-remote` Stdio bridge if the server only supports legacy HTTP+SSE or requires interactive OAuth / custom headers.
4. **Tools Missing or Invalid:** Confirm tool definitions produce valid JSON Schema `inputSchema` objects and start a fresh session after editing `mcp_config.json`.
