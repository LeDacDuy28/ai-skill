---
name: brainstorming
description: >-
  Interactive design and ideation skill for refining vague ideas, feature requests, or system changes into structured specifications before writing code. Leverages Antigravity's interactive ask_question modal, /plan, and /grill-me workflows to explore user intent, analyze architectural trade-offs, and produce verified implementation blueprints. Activate when starting a new project or feature, exploring technical solutions, designing architecture from scratch, or when requirements need structured clarification.
---

# Brainstorming & Design Exploration for Antigravity IDE

A collaborative ideation and specification workflow designed for Google Antigravity IDE. Helps transform vague requests or complex architectural ideas into battle-tested specifications before a single line of production code is written.

---

## 1. Core Operating Principles

1. **One Decision at a Time:** Never overwhelm the user with a giant wall of questions. Isolate core architectural decisions sequentially.
2. **Interactive Choices via `ask_question`:** Utilize Antigravity's native `ask_question` tool to present structured, multiple-choice options with clear trade-offs, allowing quick clicks while preserving a default write-in option.
3. **Always Propose 2-3 Alternatives:** Don't just give one default answer. Compare at least two distinct approaches (e.g. Simple vs Extensible, In-Memory vs Distributed) with explicit pros, cons, and recommendations.
4. **YAGNI (You Aren't Gonna Need It) by Default:** Actively challenge over-engineering and trim speculative complexity from early designs.
5. **Incremental Validation:** Present the emerging architecture in digestible chunks (200-300 words), verifying alignment before moving to the next section.

---

## 2. Antigravity Brainstorming Lifecycle

```mermaid
graph TD
    A[Step 1: Context Discovery<br/>Read workspace, stack, existing architecture] --> B[Step 2: Interactive Interview<br/>Use ask_question for requirements & constraints]
    B --> C[Step 3: Comparative Analysis<br/>Evaluate 2-3 technical approaches with trade-offs]
    C --> D[Step 4: Design Blueprint<br/>Generate Markdown Artifact with Mermaid & DTOs]
    D --> E[Step 5: Hand-off to Execution<br/>Recommend /plan or /grill-me for execution steps]
```

### Phase 1: Context Discovery
Before asking questions, inspect the current workspace:
- Check existing dependencies (`package.json`, `pyproject.toml`, `go.mod`).
- Review database models, existing folder patterns, and git history.
- Ground all suggestions in the user's actual technology stack.

### Phase 2: Interactive Interview via `ask_question`
When requirements are ambiguous, trigger `ask_question`:
- Focus on: **Target Scale**, **Performance SLAs**, **Data Consistency Needs**, and **Delivery Timeline**.
- Format the options as direct user decisions.
- Prefix your recommended option with `(Recommended)`.

### Phase 3: Trade-off Exploration Matrix
Present options in a clear, comparative markdown table:

| Dimension | Option A: Monolithic Service | Option B: Event-Driven Worker |
| :--- | :--- | :--- |
| **Complexity** | 🟢 Low (single process) | 🟡 Moderate (requires message queue) |
| **Throughput** | 🟡 Limited by web thread pool | 🟢 High (horizontal worker scaling) |
| **Failure Blast Radius**| 🔴 High (crash affects web traffic) | 🟢 Low (isolated in queue) |
| **Recommendation** | Ideal for MVP / Phase 1 | Ideal for high-volume production |

### Phase 4: Producing the Specification Artifact
Once aligned, generate a persistent markdown design document in `docs/plans/YYYY-MM-DD-<topic>-spec.md`:
- **Executive Summary & Scope**
- **Architecture Diagram (Mermaid)**
- **Data Contracts & Schemas**
- **Edge Cases & Failure Recovery**
- **Test Strategy**

### Phase 5: Transition to Execution
Suggest Antigravity commands:
- *"You can use the `/plan` command to generate an executable step-by-step checklist."*
- *"You can use the `/grill-me` command if you'd like to stress-test this architecture with an adversarial design interview."*
