# Multi-Agent Architectural Patterns & Orchestration

Systematic guide to architecting robust, controllable autonomous agents and multi-agent topologies.

---

## 1. Multi-Agent Topologies

### 1.1 Supervisor / Worker (Hierarchical Delegation)
A lead orchestrator agent parses user intent, breaks down goals into discrete tasks, delegates to specialized subagents, and synthesizes outputs.

```mermaid
graph TD
    User --> Supervisor[Supervisor Agent]
    Supervisor --> W1[Research Subagent]
    Supervisor --> W2[Coding Subagent]
    Supervisor --> W3[Testing Subagent]
    W1 --> Supervisor
    W2 --> Supervisor
    W3 --> Supervisor
```

- **Strengths:** Clear chain of command, centralized context synthesis, prevents subagents from conflicting.
- **Rules:** Workers should NOT communicate peer-to-peer; all state hand-offs pass back through the supervisor.

### 1.2 Router / Triage Architecture
A fast classifier model (or lightweight agent) inspects the prompt and routes execution directly to the most appropriate single-purpose agent.

- **Strengths:** Minimal token overhead, avoids multi-agent roundtrips for straightforward tasks.

---

## 2. Agent Failure Modes & Defensive Mitigations

| Failure Mode | Root Cause | Architectural Mitigation |
| :--- | :--- | :--- |
| **Infinite Tool Loop** | Agent calls failing tool repeatedly hoping for different outcome | Hard iteration cap ($N \le 15$), exponential backoff, reflection step |
| **Tool Overload & Hallucination** | Registering 30+ tools at once in system prompt | Dynamic tool registry with progressive disclosure / semantic tool retrieval |
| **Context Window Exhaustion** | Storing raw, unfiltered tool observations (e.g. 100KB HTML) | Summarization buffer, truncate tool observations at boundary, store in scratch files |
| **Cascading Multi-Agent Errors** | Hallucination in Agent 1 accepted as ground truth by Agent 2 | Verifier agent, human-in-the-loop checkpoints before irreversible actions |

---

## 3. Tool Definition Engineering

```json
{
  "name": "query_database",
  "description": "Execute a read-only SQL query against the customer database. Use this ONLY for SELECT operations. NEVER attempt mutations.",
  "parameters": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "Valid PostgreSQL SELECT statement (e.g. 'SELECT id, email FROM users WHERE status = $1 LIMIT 10')"
      },
      "max_rows": {
        "type": "integer",
        "description": "Maximum number of rows to return (1-100). Default is 20.",
        "default": 20
      }
    },
    "required": ["query"]
  }
}
```

> [!CAUTION]
> Always enforce strict authorization boundaries and dry-run mechanisms on tools that execute real-world mutations (payments, email sending, database deletes).
