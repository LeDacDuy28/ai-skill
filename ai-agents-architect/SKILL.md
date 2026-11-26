---
name: ai-agents-architect
description: >-
  Systems architecture skill for designing and building production-grade autonomous AI agents, multi-agent systems, and tool-use workflows. Covers ReAct execution loops, function calling schema optimization, memory/context window management, subagent delegation patterns (Supervisor-Worker, Router), human-in-the-loop checkpoints, and agent observability. Activate when designing AI agent architectures, building tool-calling agents, debugging infinite agent loops, evaluating tool schemas, or orchestrating multi-agent systems.
---

# AI Agents Architect Skill for Antigravity IDE

A rigorous architectural engineering toolkit tailored for Google Antigravity IDE. Guides the design, implementation, and hardening of autonomous single-agent and multi-agent systems.

---

## 1. Automated Agent Tooling & Schema Validator

Validate tool schemas and function calling JSON specs with zero dependencies:

```bash
# Audit tool definitions for missing parameter descriptions, parameter overload, and ambiguity
python ~/.gemini/config/skills/ai-agents-architect/scripts/agent_tool_evaluator.py path/to/tools.json
```

---

## 2. In-Depth Reference Documentation

- [Multi-Agent Patterns & Orchestration](./references/multi_agent_patterns.md): Supervisor-worker delegation, Router patterns, memory eviction strategies, and mitigations for agent failure modes (infinite loops, tool overload, cascading hallucinations).

---

## 3. Core Architectural Principles for Autonomous Agents

### 1. The Finite Autonomy Boundary
Never grant an agent unbounded loops without strict guardrails:
- Always enforce `max_iterations` (default: 10–15).
- Always include early termination conditions.
- For destructive actions (file deletes, payment triggers, git push), enforce **Human-in-the-Loop** confirmation.

### 2. Tool Schema Quality Over Quantity
- Tool descriptions are instructions to the model. State **what** it does, **when** to use it, and **when NOT** to use it.
- Keep tool count under 10 per agent state. For expansive toolsets, use dynamic tool retrieval or hierarchical routing.
- Keep parameter counts $\le 5$ per tool to maintain reasoning accuracy.

### 3. Context & Memory Hygiene
- Raw observations (e.g. huge JSON dumps or web scrapes) must be truncated or summarized before re-entering conversation context.
- Use sliding window context + key-value memory retrieval to prevent degradation on long trajectories.

---

## 4. Antigravity Agent Engineering Workflow

When building or refining an AI agent system in Antigravity:
1. **Define the Topology:** Determine whether single-agent ReAct, Plan-and-Execute, or Supervisor-Worker multi-agent is required.
2. **Design Tool Schemas:** Write strict schemas and test them using [`agent_tool_evaluator.py`](./scripts/agent_tool_evaluator.py).
3. **Implement Guardrails:** Add iteration limits, timeout budgets, and state recovery handlers.
4. **Trace & Observe:** Implement structured logging of `(Thought, Action, Observation, Reflection)` cycles.
