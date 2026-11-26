# Using MCP Tools in Antigravity Skills & Plugins

Guide to discovering, documenting, calling, and testing MCP tools in Google Antigravity IDE workflows, Skills, and Plugins. See also [MCP Integration Guide](../SKILL.md), [Server Types](./server-types.md), and [Authentication & Secret Hygiene](./authentication.md).

---

## 1. How Antigravity Exposes MCP Tools

Once an MCP server is registered in `~/.gemini/config/mcp_config.json` or `plugins/<plugin_name>/mcp_config.json` and connects successfully:

1. **Tool Discovery:** Antigravity queries the server (`tools/list`) for all available tools and their JSON Schema `inputSchema` definitions.
2. **Tool Injection:** Discovered tools are automatically added to the agent's toolset and system prompt. Plugin server tools are automatically prefixed or namespaced by Antigravity if necessary to avoid naming collisions across plugins.
3. **Execution:** When the agent invokes an MCP tool, the Language Server routes the call to the target MCP server and returns the tool output to the agent.

### Scoping & UI Inspection
- **Global Servers (`~/.gemini/config/mcp_config.json`):** Active in all workspaces and conversations.
- **Plugin Servers (`plugins/<plugin_name>/mcp_config.json`):** Active only when the parent plugin is enabled.
- **UI Inspection:** Open **Additional Options (...) > MCP Servers** in Antigravity to view active servers, connection status, tool names, descriptions, and parameter schemas.

---

## 2. Packaging & Referencing MCP Tools in Plugins & Skills

Antigravity plugins bundle MCP servers alongside Skills and Rules in a single unit (`plugins/<plugin_name>/`):

```text
plugins/team-tracker/
├── plugin.json
├── mcp_config.json
├── rules/
│   └── AGENTS.md
└── skills/
    └── task-workflow/
        └── SKILL.md
```

Inside a Skill's `SKILL.md` (which uses `name` and `description` YAML frontmatter), guide the agent on **when** and **how** to invoke the server's tools by their natural tool names, validate required inputs before calling, and document prerequisites:

```markdown
---
name: task-workflow
description: >-
  Search, triage, and create team tasks via the project tracker MCP server.
  Use when asked to look up open issues, log a bug, or generate a sprint summary.
---

# Team Task Workflow

## Prerequisites
Verify the `team-tracker` MCP server is connected under **Additional Options (...) > MCP Servers**.

## Searching Tasks
1. Call `search_tasks` with explicit filters (`project_id`, `status`, `limit`).
2. Summarize matching task IDs, owners, and due dates.

## Creating Tasks
1. Confirm required fields from the user: title, project ID, and priority.
2. Call `create_task` with validated arguments.
3. Return the created task ID and confirmation details.
```

---

## 3. Tool Call Patterns & Parameter Schemas

### 3.1 Common Workflow Patterns

1. **Validated Single Call:**
   - Check required inputs (non-empty strings, valid ISO `YYYY-MM-DD` dates, expected enums) before invoking the MCP tool.
   - Execute the call, inspect the result, and present a clear confirmation.
2. **Sequential Dependent Calls:**
   - Query first (e.g., `search_records`) to resolve canonical IDs, create or update only if missing (`create_record` / `update_record`), and verify final state.
3. **Filtered Batch Queries (Avoid N+1 Calls):**
   - Prefer a single filtered search call (`search_items` with `status="active"` and `limit=100`) over looping individual `get_item` calls per ID.
4. **Graceful Error Handling & Bounded Retries:**
   - Distinguish transient errors (rate limits, temporary network timeouts -> bounded retry with backoff) from permanent errors (invalid arguments, HTTP `401`/`403` -> stop immediately and surface actionable remediation).

### 3.2 Designing Clear `inputSchema` Contracts
Antigravity populates tool arguments directly from each tool's JSON Schema `inputSchema`. Clear types, descriptions, enums, and `required` arrays dramatically reduce tool-call errors:

```json
{
  "name": "create_task",
  "description": "Create a new task in the team tracker",
  "inputSchema": {
    "type": "object",
    "properties": {
      "title": {
        "type": "string",
        "description": "Short, actionable task title"
      },
      "project_id": {
        "type": "string",
        "description": "Target project identifier"
      },
      "due_date": {
        "type": "string",
        "description": "Optional due date in YYYY-MM-DD format"
      }
    },
    "required": ["title", "project_id"]
  }
}
```

---

## 4. Response Handling, Performance & UX

- **Partial Success:** For multi-item updates, track succeeded vs. failed IDs separately and report exact counts plus failed item reasons.
- **Parallel Independent Calls:** When fetching independent datasets (e.g., project metadata, member list, and labels), allow parallel tool calls rather than serializing them unnecessarily.
- **Reuse Results in Context:** Avoid re-querying immutable or recently fetched records within the same conversation turn unless state has changed.
- **Actionable User Feedback:** Translate raw MCP errors into concrete next steps (e.g., check authentication env vars, verify target resource permissions, or inspect **Additional Options (...) > MCP Servers**).

---

## 5. Testing & Troubleshooting MCP Tools in Antigravity

### 5.1 Verification Workflow
1. **Validate `mcp_config.json` syntax:** Confirm valid JSON with `"mcpServers"` as the top-level wrapper—compare against [stdio-server.json](../examples/stdio-server.json), [http-server.json](../examples/http-server.json), and the legacy SSE `mcp-remote` bridge config [sse-server.json](../examples/sse-server.json).
2. **Test the server standalone:**
   - For Stdio servers, run the server command directly in a terminal or inspect `tools/list` and `tools/call` with MCP Inspector (`npx @modelcontextprotocol/inspector <command> <args...>`).
   - Confirm zero debug logs are printed to `stdout`.
3. **Verify in Antigravity UI:** Open **Additional Options (...) > MCP Servers** and confirm the server shows as connected with all expected tools listed.
4. **Exercise End-to-End Scenarios:** Start a fresh conversation and test valid calls, missing/invalid parameters, empty search results, and authentication error paths.

### 5.2 Common Issues
- **Tools Not Appearing:**
  - Check `mcp_config.json` path (`~/.gemini/config/mcp_config.json` or `plugins/<name>/mcp_config.json`) and ensure `plugin.json` exists for plugin servers.
  - Ensure the server exposes valid JSON Schema `inputSchema` objects and starts without `stdout` pollution.
  - Start a new session or reload MCP configuration after edits.
- **Tool Calls Failing Parameter Validation:**
  - Compare the agent's arguments against the schema shown in **Additional Options (...) > MCP Servers**; tighten field descriptions and `required` lists on the server side.
- **Slow Latency or Timeouts:**
  - Replace N+1 per-item calls with filtered batch queries and tune upstream pagination limits.
