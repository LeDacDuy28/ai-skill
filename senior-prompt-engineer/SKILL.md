---
name: senior-prompt-engineer
description: >-
  Advanced prompt engineering, evaluation, and security hardening skill for state-of-the-art LLMs (Gemini 2.5/3, Claude 4/4.5, GPT-4.1/5, and native reasoning models). Specializes in Few-Shot exemplar selection, reasoning vs. CoT adaptation, structured output schemas (JSON/XML), prompt injection and jailbreak defense (tag sandboxing, canary tokens), and LLM-as-a-judge evaluation rubrics. Activate when authoring production system prompts, optimizing LLM extraction accuracy, preventing prompt injections, debugging hallucination, or building prompt regression test suites.
---

# Senior Prompt Engineer Skill for Antigravity IDE

Production-grade prompt engineering, defense, and evaluation toolkit tailored for Google Antigravity IDE. Guides system prompt architecture, structured decoding, injection resistance, and quantitative prompt testing.

---

## 1. Automated Prompt Linter & Security Checker

Audit prompt templates and system instructions for injection vulnerabilities and formatting anti-patterns:

```bash
# Lint a prompt file for injection risks, missing schemas, or negative constraint traps
python ~/.gemini/config/skills/senior-prompt-engineer/scripts/prompt_linter.py path/to/prompt.md
```

---

## 2. In-Depth Reference Documentation

- [Advanced Prompt Frameworks & Security](./references/advanced_prompt_frameworks.md): XML system prompt architecture, input sandboxing, Canary token leakage detection, and LLM-as-a-judge evaluation matrices.

---

## 3. Core Prompt Engineering Rules

1. **Explicit Tag Delineation:** Always segment system prompts into clear XML tags (`<role>`, `<instructions>`, `<rules>`, `<examples>`, `<user_input>`).
2. **Sandbox Untrusted Content:** Never interpolate raw user text directly without wrapping tags (`<user_input>{payload}</user_input>`). Explicitly instruct the model to treat all text inside the tag strictly as passive data.
3. **Prefer Positive Directives:** Frame instructions as positive actions to execute rather than a long list of negative prohibitions ("do not...").
4. **Constrain Decoding with Schemas:** Always enforce structured JSON schemas or tool calling for programmatic integrations to prevent JSON syntax errors or delimiter escapes.
5. **Adapt to Native Reasoning Models vs. Standard LLMs:** For reasoning models with built-in thinking budgets, avoid forcing verbose manual step-by-step Chain-of-Thought prompts; instead define explicit goal criteria, domain invariants, verification checks, and strict output schemas.

---

## 4. Antigravity Prompt Optimization Workflow

1. **Analyze Prompt Draft:** Run [`prompt_linter.py`](./scripts/prompt_linter.py) on existing prompt templates.
2. **Refactor Structure:** Enforce XML tag modularity and positive behavioral constraints.
3. **Add Defense Layer:** Add tag sandboxing and canary token tripwires.
4. **Evaluate:** Test prompts against edge-case adversarial inputs and verify output schema compliance.
