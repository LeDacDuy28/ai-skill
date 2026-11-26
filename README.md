# Agent Skills Collection

A unified, portable collection of **145** modular agent skills (`SKILL.md` playbooks, references, and helper scripts) compatible with AI coding agents (Claude Code, Antigravity, Cursor, Copilot, etc.).

## Categories

- [Frontend, UI/UX & Web Standards](#frontend-uiux--web-standards) (21)
- [Animations & Video (GSAP & Remotion)](#animations--video-gsap--remotion) (17)
- [Backend, Mobile, Systems & Databases](#backend-mobile-systems--databases) (14)
- [AI, Machine Learning & Vector Search (Qdrant / Hugging Face)](#ai-machine-learning--vector-search-qdrant--hugging-face) (20)
- [Engineering Principles](#engineering-principles) (24)
- [Code Quality, Testing & Verification](#code-quality-testing--verification) (17)
- [Security & Reverse Engineering](#security--reverse-engineering) (3)
- [DevOps, Tooling & Git Workflows](#devops-tooling--git-workflows) (6)
- [Agent Workflows, Analysis & Writing](#agent-workflows-analysis--writing) (23)

## Frontend, UI/UX & Web Standards

| Skill | Description |
| :--- | :--- |
| [`ai-seo`](./ai-seo/SKILL.md) | When the user wants to optimize content for AI search engines, get cited by LLMs, or appear in AI-generated answers. Also use when the user mentions 'AI SEO,' 'AEO,' 'GEO,'... |
| [`antfu`](./antfu/SKILL.md) | Anthony Fu's opinionated tooling and conventions for JavaScript/TypeScript projects. Use when setting up new projects, configuring ESLint/Prettier alternatives, monorepos,... |
| [`clone-website`](./clone-website/SKILL.md) | Rebuild existing web pages as working local code, matching their real content, assets, responsive layout, and interactions. Use for website cloning, replication, or reverse... |
| [`core-web-vitals`](./core-web-vitals/SKILL.md) | Optimize Core Web Vitals (LCP, INP, CLS) for better page experience and search ranking. Use when asked to "improve Core Web Vitals", "fix LCP", "reduce CLS", "optimize INP",... |
| [`frontend-design`](./frontend-design/SKILL.md) | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices that don't... |
| [`make-bot-ui`](./make-bot-ui/SKILL.md) | Use when building a custom UI (page, dashboard, buttons) that should wake a Grok Bot over a webhook, when the user must provide a webhook sender key, or when exposing that UI... |
| [`nextjs`](./nextjs/SKILL.md) | Comprehensive performance optimization, Core Web Vitals remediation, Server Actions engineering, and code quality for Next.js (15/16) and React (19 / 19.3) applications. Use... |
| [`nuxt`](./nuxt/SKILL.md) | Nuxt full-stack Vue framework with SSR, auto-imports, and file-based routing. Use when working with Nuxt apps, server routes, useFetch, middleware, or hybrid rendering. |
| [`pinia`](./pinia/SKILL.md) | Pinia official Vue state management library, type-safe and extensible. Use when defining stores, working with state/getters/actions, or implementing store patterns in Vue apps. |
| [`senior-frontend`](./senior-frontend/SKILL.md) | You MUST use this whenever you build, change or review user interface code, including small UI tweaks and when the user is in a hurry: pages, components, forms, lists, tables,... |
| [`ui-ux-pro-max`](./ui-ux-pro-max/SKILL.md) | UI/UX design intelligence. 50 styles, 21 palettes, 50 font pairings, 20 charts, 9 stacks (React, Next.js, Vue, Svelte, SwiftUI, React Native, Flutter, Tailwind, shadcn/ui).... |
| [`unocss`](./unocss/SKILL.md) | UnoCSS instant atomic CSS engine, superset of Tailwind CSS. Use when configuring UnoCSS, writing utility rules, shortcuts, or working with presets like Wind, Icons, Attributify. |
| [`vite`](./vite/SKILL.md) | Vite build tool configuration, plugin API, SSR, and Vite 8 Rolldown migration. Use when working with Vite projects, vite.config.ts, Vite plugins, or building libraries/SSR apps... |
| [`vitepress`](./vitepress/SKILL.md) | VitePress static site generator powered by Vite and Vue. Use when building documentation sites, configuring themes, or writing Markdown with Vue components. |
| [`vue`](./vue/SKILL.md) | Vue 3 Composition API, script setup macros, reactivity system, and built-in components. Use when writing Vue SFCs, defineProps/defineEmits/defineModel, watchers, or using... |
| [`web-design-guidelines`](./web-design-guidelines/SKILL.md) | Review UI code for Web Interface Guidelines compliance. Use when asked to "review my UI", "check accessibility", "audit design", "review UX", or "check my site against best... |
| [`website-accessibility`](./website-accessibility/SKILL.md) (`accessibility`) | Audit and improve web accessibility following WCAG 2.2 guidelines. Use when asked to "improve accessibility", "a11y audit", "WCAG compliance", "screen reader support",... |
| [`website-best-practices`](./website-best-practices/SKILL.md) (`best-practices`) | Apply modern web development best practices for security, compatibility, and code quality. Use when asked to "apply best practices", "security audit", "modernize code", "code... |
| [`website-performance`](./website-performance/SKILL.md) (`performance`) | Optimize web performance for faster loading and better user experience. Use when asked to "speed up my site", "optimize performance", "reduce load time", "fix slow loading",... |
| [`website-quality-audit`](./website-quality-audit/SKILL.md) (`web-quality-audit`) | Comprehensive web quality audit covering performance, accessibility, SEO, and best practices. Use when asked to "audit my site", "review web quality", "run lighthouse audit",... |
| [`website-seo`](./website-seo/SKILL.md) (`seo`) | Optimize for search engine visibility and ranking. Use when asked to "improve SEO", "optimize for search", "fix meta tags", "add structured data", "sitemap optimization", or... |

## Animations & Video (GSAP & Remotion)

| Skill | Description |
| :--- | :--- |
| [`gsap-core`](./gsap-core/SKILL.md) | Official GSAP skill for the core API — gsap.to(), from(), fromTo(), easing, duration, stagger, defaults, gsap.matchMedia() (responsive, prefers-reduced-motion). Use when the... |
| [`gsap-frameworks`](./gsap-frameworks/SKILL.md) | Official GSAP skill for Vue, Svelte, and other non-React frameworks — lifecycle, scoping selectors, cleanup on unmount. Use when the user wants animation in Vue, Nuxt, Svelte,... |
| [`gsap-performance`](./gsap-performance/SKILL.md) | Official GSAP skill for performance — prefer transforms, avoid layout thrashing, will-change, batching. Use when optimizing GSAP animations, reducing jank, or when the user... |
| [`gsap-plugins`](./gsap-plugins/SKILL.md) | Official GSAP skill for GSAP plugins — registration, ScrollToPlugin, ScrollSmoother, Flip, Draggable, Inertia, Observer, SplitText, ScrambleText, SVG and physics plugins,... |
| [`gsap-react`](./gsap-react/SKILL.md) | Official GSAP skill for React — useGSAP hook, refs, gsap.context(), cleanup. Use when the user wants animation in React or Next.js, or asks about GSAP with React, useGSAP, or... |
| [`gsap-scrolltrigger`](./gsap-scrolltrigger/SKILL.md) | Official GSAP skill for ScrollTrigger — scroll-linked animations, pinning, scrub, triggers. Use when building or recommending scroll-based animation, parallax, pinned sections,... |
| [`gsap-timeline`](./gsap-timeline/SKILL.md) | Official GSAP skill for timelines — gsap.timeline(), position parameter, nesting, playback. Use when sequencing animations, choreographing keyframes, or when the user asks... |
| [`gsap-utils`](./gsap-utils/SKILL.md) | Official GSAP skill for gsap.utils — clamp, mapRange, normalize, interpolate, random, snap, toArray, wrap, pipe. Use when the user asks about gsap.utils, clamp, mapRange,... |
| [`remotion-captions`](./remotion-captions/SKILL.md) | Transcribing, displaying and animating captions |
| [`remotion-docs`](./remotion-docs/SKILL.md) | Search Remotion documentation |
| [`remotion-interactivity`](./remotion-interactivity/SKILL.md) | Structure Remotion markup for interactivity |
| [`remotion-maps`](./remotion-maps/SKILL.md) | Remotion Map animation knowledge |
| [`remotion-markup`](./remotion-markup/SKILL.md) | Content, animation and effects best practices |
| [`remotion-multimedia`](./remotion-multimedia/SKILL.md) | Interacting with Mediabunny |
| [`remotion-render`](./remotion-render/SKILL.md) | Export a Remotion video |
| [`remotion-saas`](./remotion-saas/SKILL.md) | Build an app with Remotion |
| [`remotion-studio`](./remotion-studio/SKILL.md) | Preview a Remotion video |

## Backend, Mobile, Systems & Databases

| Skill | Description |
| :--- | :--- |
| [`app-builder`](./app-builder/SKILL.md) | Master application building and scaffolding orchestrator for Google Antigravity IDE. Analyzes natural language project requests, selects optimal tech stacks (Next.js, FastAPI,... |
| [`app-store-optimization`](./app-store-optimization/SKILL.md) | Complete App Store Optimization (ASO) toolkit for mobile applications on Apple App Store and Google Play Store. Provides automated Python tools and strategies for keyword... |
| [`database-architect`](./database-architect/SKILL.md) | Expert database architect specializing in data layer design from scratch, technology selection, schema modeling, and scalable database architectures. |
| [`mcp-integration`](./mcp-integration/SKILL.md) | Model Context Protocol (MCP) engineering and server integration skill for Google Antigravity IDE. Guides configuring, building, testing, and debugging Stdio and Streamable HTTP... |
| [`mobile-design`](./mobile-design/SKILL.md) | Mobile-first UX design, architecture, and ergonomics skill for iOS (SwiftUI, HIG) and Android (Jetpack Compose, Material Design 3) across React Native, Flutter, and native... |
| [`nestjs`](./nestjs/SKILL.md) | Architect, review, and optimize enterprise-grade NestJS backend services. Covers Clean Architecture/DDD, Prisma/TypeORM, dependency injection discipline, security guards,... |
| [`nitro`](./nitro/SKILL.md) | Nitro is the framework-agnostic server toolkit (powering Nuxt) for building and deploying web servers anywhere. Use when working with nitro.config, server routes/event... |
| [`python-pro`](./python-pro/SKILL.md) | Advanced modern Python 3.12-3.15 engineering and Clean Code skill focusing on production-grade standards, high-performance async workflows (asyncio TaskGroup, free-threaded... |
| [`rust-skills`](./rust-skills/SKILL.md) | Comprehensive Rust coding guidelines with 265 rules across 26 categories. Use when writing, reviewing, or refactoring Rust code. Covers ownership, error handling, async... |
| [`senior-architect`](./senior-architect/SKILL.md) | Enterprise and distributed systems architecture skill. Guides high-level system design, modular monolith vs microservices decomposition, event-driven architectures... |
| [`senior-backend`](./senior-backend/SKILL.md) | Senior backend engineering and architecture skill for designing and building production-grade backend systems across Node.js/TypeScript (Express, NestJS, Fastify), Python... |
| [`senior-data-engineer`](./senior-data-engineer/SKILL.md) | Senior data engineering and analytics infrastructure skill for building reliable, scalable batch and streaming pipelines. Covers Medallion Lakehouse architecture (Apache... |
| [`senior-fullstack`](./senior-fullstack/SKILL.md) | Senior fullstack architecture and development skill unifying React/Next.js frontends, Node/TypeScript/Python backends, and datastores. Enforces end-to-end type safety (tRPC,... |
| [`typescript-best-practices`](./typescript-best-practices/SKILL.md) | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |

## AI, Machine Learning & Vector Search (Qdrant / Hugging Face)

| Skill | Description |
| :--- | :--- |
| [`ai-agents-architect`](./ai-agents-architect/SKILL.md) | Systems architecture skill for designing and building production-grade autonomous AI agents, multi-agent systems, and tool-use workflows. Covers ReAct execution loops, function... |
| [`huggingface-datasets`](./huggingface-datasets/SKILL.md) (`huggingface-best`) | Use when the user asks about finding the best, top, or recommended model for a task, wants to know what AI model to use, or wants to compare models by benchmark scores.... |
| [`huggingface-llm-trainer`](./huggingface-llm-trainer/SKILL.md) | Train or fine-tune language and vision models using TRL (Transformer Reinforcement Learning) or Unsloth with Hugging Face Jobs infrastructure. Covers SFT, DPO, GRPO and reward... |
| [`huggingface-zerogpu`](./huggingface-zerogpu/SKILL.md) | AI demos and GPU compute with Gradio Spaces and Hugging Face Spaces ZeroGPU. Use when writing or reviewing code that uses `@spaces.GPU`, configuring `python_version` or... |
| [`ml-model-training`](./ml-model-training/SKILL.md) | Train ML models with scikit-learn, PyTorch, TensorFlow. Use for classification/regression, neural networks, hyperparameter tuning, or encountering overfitting, underfitting,... |
| [`qdrant-clients-sdk`](./qdrant-clients-sdk/SKILL.md) | Qdrant provides client SDKs for various programming languages, allowing easy integration with Qdrant deployments. |
| [`qdrant-deployment-options`](./qdrant-deployment-options/SKILL.md) | Guides Qdrant deployment selection. Use when someone asks 'how to deploy Qdrant', 'Docker vs Cloud', 'local mode', 'embedded Qdrant', 'Qdrant EDGE', 'which deployment option',... |
| [`qdrant-edge`](./qdrant-edge/SKILL.md) | Guides building on Qdrant Edge, the embedded in-process shard. Use when someone asks 'how to sync Edge with the server', 'keep a local shard in sync with Qdrant Cloud', 'BM25... |
| [`qdrant-model-migration`](./qdrant-model-migration/SKILL.md) | Guides embedding model migration in Qdrant without downtime. Use when someone asks 'how to switch embedding models', 'how to migrate vectors', 'how to update to a new model',... |
| [`qdrant-monitoring`](./qdrant-monitoring/SKILL.md) | Guides Qdrant monitoring and observability setup. Use when someone asks 'how to monitor Qdrant', 'what metrics to track', 'is Qdrant healthy', 'optimizer stuck', 'why is memory... |
| [`qdrant-multitenancy`](./qdrant-multitenancy/SKILL.md) | Guides tenant isolation architecture in Qdrant for multi-tenant or multi-user applications. Use when someone asks 'how to isolate customer data', 'how to build multi-tenant... |
| [`qdrant-performance-optimization`](./qdrant-performance-optimization/SKILL.md) | Navigation hub linking sub-skills for proactive Qdrant tuning: search speed, indexing performance, and memory usage optimization. Use when planning configuration or capacity... |
| [`qdrant-scaling`](./qdrant-scaling/SKILL.md) | Guides Qdrant scaling decisions. Use when someone asks 'how many nodes do I need', 'data doesn't fit on one node', 'need more throughput', 'cluster is slow', 'too many... |
| [`qdrant-search-quality`](./qdrant-search-quality/SKILL.md) | Diagnoses and improves Qdrant search relevance. Use when someone reports 'search results are bad', 'wrong results', 'low precision', 'low recall', 'irrelevant matches',... |
| [`qdrant-sizing`](./qdrant-sizing/SKILL.md) | Sizes a Qdrant deployment before it is provisioned. Use when someone asks 'how much RAM do I need', 'how many nodes', 'how big should my cluster be', 'sizing', 'capacity... |
| [`qdrant-version-upgrade`](./qdrant-version-upgrade/SKILL.md) | Covers upgrading Qdrant server and SDKs without interrupting availability or losing data integrity. Use when someone asks 'how do I upgrade Qdrant', 'can I jump from 1.15 to... |
| [`senior-data-scientist`](./senior-data-scientist/SKILL.md) | Senior data science and applied machine learning skill for tabular and predictive modeling. Specializes in rigorous cross-validation design, feature engineering (Bayesian... |
| [`senior-ml-engineer`](./senior-ml-engineer/SKILL.md) | Senior machine learning systems engineering (MLOps) and model serving skill. Specializes in low-latency inference engines (vLLM PagedAttention, SGLang RadixAttention,... |
| [`senior-prompt-engineer`](./senior-prompt-engineer/SKILL.md) | Advanced prompt engineering, evaluation, and security hardening skill for state-of-the-art LLMs (Gemini 2.5/3, Claude 4/4.5, GPT-4.1/5, and native reasoning models).... |
| [`train-sentence-transformers`](./train-sentence-transformers/SKILL.md) | Train or fine-tune sentence-transformers models across `SentenceTransformer` (bi-encoder, dense or static embedding model for retrieval, similarity, clustering, classification,... |

## Engineering Principles

| Skill | Description |
| :--- | :--- |
| [`principle-attack-the-premise`](./principle-attack-the-premise/SKILL.md) | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it. |
| [`principle-boundary-discipline`](./principle-boundary-discipline/SKILL.md) | Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and... |
| [`principle-build-the-lever`](./principle-build-the-lever/SKILL.md) | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod, script, generator, or a skill your... |
| [`principle-encode-lessons-in-structure`](./principle-encode-lessons-in-structure/SKILL.md) | Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction. Encode the rule as a lint, metadata flag, runtime check, or script... |
| [`principle-exhaust-the-design-space`](./principle-exhaust-the-design-space/SKILL.md) | Apply when facing a novel UI interaction or architectural decision with no precedent in the codebase. Build 2-3 competing prototypes and compare side by side before committing. |
| [`principle-experience-first`](./principle-experience-first/SKILL.md) | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight over implementation convenience; ship fewer polished features over more rough ones. |
| [`principle-explain-the-number`](./principle-explain-the-number/SKILL.md) | Apply before you measure, and before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency, or an eval result. Find what limits... |
| [`principle-fix-root-causes`](./principle-fix-root-causes/SKILL.md) | Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate. |
| [`principle-foundational-thinking`](./principle-foundational-thinking/SKILL.md) | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share. Get the data structures right so... |
| [`principle-guard-the-context-window`](./principle-guard-the-context-window/SKILL.md) | Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents; keep summaries in the main thread, not raw payloads. |
| [`principle-laziness-protocol`](./principle-laziness-protocol/SKILL.md) | Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias toward deletion and the smallest change that solves the problem. |
| [`principle-make-operations-idempotent`](./principle-make-operations-idempotent/SKILL.md) | Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. Converge to the same end state regardless of partial prior runs. |
| [`principle-migrate-callers-then-delete-legacy-apis`](./principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | Apply when introducing a new internal API while old callers still exist. Migrate callers and delete the old API in the same wave instead of preserving compatibility layers. |
| [`principle-minimize-reader-load`](./principle-minimize-reader-load/SKILL.md) | Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, and hidden state in the reader's head; collapse one-caller wrappers and... |
| [`principle-model-the-domain`](./principle-model-the-domain/SKILL.md) | Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files. |
| [`principle-never-block-on-the-human`](./principle-never-block-on-the-human/SKILL.md) | Apply when tempted to ask 'should I do X?' on reversible work. |
| [`principle-outcome-oriented-execution`](./principle-outcome-oriented-execution/SKILL.md) | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth intermediate states with throwaway... |
| [`principle-prove-it-works`](./principle-prove-it-works/SKILL.md) | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or... |
| [`principle-redesign-from-first-principles`](./principle-redesign-from-first-principles/SKILL.md) | Apply when integrating a new requirement into an existing design. |
| [`principle-separate-before-serializing-shared-state`](./principle-separate-before-serializing-shared-state/SKILL.md) | Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate the sharing first; serialize structurally only when one shared writer is a... |
| [`principle-sequence-verifiable-units`](./principle-sequence-verifiable-units/SKILL.md) | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units that each end in a verifiable state,... |
| [`principle-subtract-before-you-add`](./principle-subtract-before-you-add/SKILL.md) | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and stub references first, then build on the simpler base. |
| [`principle-test-behavior-not-implementation`](./principle-test-behavior-not-implementation/SKILL.md) | Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the test fails when that behavior breaks and keeps passing when only the... |
| [`principle-type-system-discipline`](./principle-type-system-discipline/SKILL.md) | Apply when designing types, reviewing a function signature, or writing code in any statically-typed language. Make illegal states unrepresentable, brand semantic primitives,... |

## Code Quality, Testing & Verification

| Skill | Description |
| :--- | :--- |
| [`antfu-simplify`](./antfu-simplify/SKILL.md) | Simplify the changes of the current PR or working tree with an ablation study - remove each piece of the diff and keep only what is proven needed - so the result has just-right... |
| [`benchmark-checklist`](./benchmark-checklist/SKILL.md) | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happened) before you report or act on it. Use when you run a benchmark... |
| [`blast-radius`](./blast-radius/SKILL.md) | Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fact it's safe because of by running real code instead of writing it up. Use... |
| [`clean-code`](./clean-code/SKILL.md) | Pragmatic coding standards - concise, direct, no over-engineering, no unnecessary comments |
| [`code-reviewer`](./code-reviewer/SKILL.md) | Comprehensive code review skill for pull requests, git diffs, commits, and full codebases across TypeScript, JavaScript, Python, Go, Rust, Java, and C#. Performs automated code... |
| [`correct`](./correct/SKILL.md) | Find the mistakes agents keep repeating in this repo and make each one impossible. Try architecture first, then types, then a lint whose error names the fix, then a test, and... |
| [`create-formal-verification-skill`](./create-formal-verification-skill/SKILL.md) | Generate a project-local skill that formally verifies the code where a bug costs the most and tests reach the least, in any language, with whichever verification tool fits. Use... |
| [`create-verification-skill`](./create-verification-skill/SKILL.md) | Generate a project-local verification skill that drives your app the way a user does — any language, framework, or platform. Use for /create-verification-skill, \"make a... |
| [`maintain-formal-verification-skill`](./maintain-formal-verification-skill/SKILL.md) | Bring a project's formal verification back in line with the code after the code changes: find the commits that touched verified code, update the model, harness, or properties... |
| [`maintain-verification-skill`](./maintain-verification-skill/SKILL.md) | Periodic pass that keeps a project's verification skill and feature map honest: parallel source readers per feature, one live session driving every feature, at most one PR of... |
| [`no-comments`](./no-comments/SKILL.md) | Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed constraints. |
| [`research-engineer`](./research-engineer/SKILL.md) | Academic computer science research engineer skill operating with uncompromising scientific rigor, objective criticism, and mathematical correctness. Enforces zero... |
| [`spec-driven-development`](./spec-driven-development/SKILL.md) | Creates specs before coding. Use when starting a new project, feature, or significant change and no specification exists yet. Use when requirements are unclear, ambiguous, or... |
| [`statechart`](./statechart/SKILL.md) | Check a TLA+ model of a system that moves between states, such as a product flow, a protocol, or a service, and draw it as a Mermaid statechart. The report gives the shortest... |
| [`tdd`](./tdd/SKILL.md) | Use only when the user explicitly asks for TDD, a failing test, or a regression test, OR when the bug has an obvious cheap local test target. Skip when the test path is... |
| [`test-driven-development`](./test-driven-development/SKILL.md) | Drives development with tests. Use when implementing any logic, fixing any bug, or changing any behavior. Use when you need to prove that code works, when a bug report arrives,... |
| [`vitest`](./vitest/SKILL.md) | Vitest fast unit testing framework powered by Vite with Jest-compatible API. Use when writing tests, mocking, configuring coverage, or working with test filtering and fixtures. |

## Security & Reverse Engineering

| Skill | Description |
| :--- | :--- |
| [`reverse-engineer-anything`](./reverse-engineer-anything/SKILL.md) | Reverse engineer native, managed, Electron/JavaScript, packaged, firmware, and browser targets with REA, and build agent environments (AgentEnv bundles) of web applications... |
| [`security`](./security/SKILL.md) (`agent-red-teaming`) | Plan, execute, document, and retest authorized security assessments of AI agents and multi-agent workflows using safe adversarial cases, synthetic identities, canaries, and... |
| [`security-audit`](./security-audit/SKILL.md) | Security guidance and vulnerability review for codebases, APIs, services, CLI tools, libraries, and daemons. Use for security questions, focused reviews, vulnerability... |

## DevOps, Tooling & Git Workflows

| Skill | Description |
| :--- | :--- |
| [`antfu-create-pr`](./antfu-create-pr/SKILL.md) | Create a reviewable GitHub pull request from the current branch with a Conventional Commits title, a concise evidence-based body, and before/after screenshots for UI changes.... |
| [`antfu-issue-triage`](./antfu-issue-triage/SKILL.md) | Triage open issues and PRs of the current GitHub repo - find already-fixed, duplicate, and spam items, suggest labels, gauge demand from reactions and comments, then present a... |
| [`antfu-query`](./antfu-query/SKILL.md) | Interview the user relentlessly about a plan, decision, or idea until reaching a shared understanding, using the agent's interactive question tool (not plain text). Use when... |
| [`docker-expert`](./docker-expert/SKILL.md) | Docker containerization expert with deep knowledge of multi-stage builds, image optimization, container security, Docker Compose orchestration, and production deployment... |
| [`pnpm`](./pnpm/SKILL.md) | Node.js package manager with strict dependency resolution. Use when running pnpm specific commands, configuring workspaces via pnpm-workspace.yaml, or managing dependencies... |
| [`setup-pstack`](./setup-pstack/SKILL.md) | Configure which models pstack uses per role and at what reasoning budget. Detects your available models and writes an always-applied rule that overrides the skill defaults. Use... |

## Agent Workflows, Analysis & Writing

| Skill | Description |
| :--- | :--- |
| [`architect`](./architect/SKILL.md) | Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /architect, 'architect this', 'design this', or... |
| [`arena`](./arena/SKILL.md) | Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this', 'throw it in the arena', or when one... |
| [`automate-me`](./automate-me/SKILL.md) | Use for \"automate me\", \"create/update/refresh my -mode skill\", \"turn/capture my preferences or working style into a skill\", or wanting agents to follow how the user... |
| [`brainstorming`](./brainstorming/SKILL.md) | Interactive design and ideation skill for refining vague ideas, feature requests, or system changes into structured specifications before writing code. Leverages Antigravity's... |
| [`bro`](./bro/SKILL.md) | Restate the last message in plain human language, with no jargon. |
| [`figure-it-out`](./figure-it-out/SKILL.md) | Design an auditable playbook when no narrower one fits: a large migration, an ambitious multi-part change, or work a human reviews after stepping away. Scales rigor to the... |
| [`how`](./how/SKILL.md) | Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns... |
| [`humanizer`](./humanizer/SKILL.md) | Rewrites AI-generated text to sound natural and human by removing "AI-isms" (verbose, sycophantic, or formulaic patterns). Based on Wikipedia's AI cleanup guidelines. Adapted... |
| [`in-your-own-words`](./in-your-own-words/SKILL.md) | Restate in your own words what you think the user's goals are and what problem they're trying to solve. Use for /in-your-own-words. |
| [`interrogate`](./interrogate/SKILL.md) | Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test this code\", \"find blind spots\", or \"tear this apart\".... |
| [`ketchup`](./ketchup/SKILL.md) | Catch the user up on what changed in this chat since their last message, in plain words and small visuals. List every item waiting on them with what they need to decide it from... |
| [`ketchup-video`](./ketchup-video/SKILL.md) | Catch the user up like /ketchup, with a short subtitled video of slides for what happened and the waiting calls as text under it. Use for /ketchup-video. |
| [`poteto-help`](./poteto-help/SKILL.md) | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook, or principle for a task. Type /poteto-help with a question. |
| [`poteto-mode`](./poteto-mode/SKILL.md) | poteto's agent style for concise, detailed responses, deliberate subagents, unslopped prose, simple code, and verified work. Use for poteto, /poteto-mode, or requests to work... |
| [`recall`](./recall/SKILL.md) | Reconstruct your recent working context from your own chat history, live state, and the shared record (user reports, prior fixes, incidents), then hand back a tight... |
| [`reflect`](./reflect/SKILL.md) | Spawn three parallel review subagents over the active transcript, surface learnings, and route each to a concrete edit on an existing skill. Use when the user says reflect. |
| [`sharpen`](./sharpen/SKILL.md) | Make a task deeper, not bigger, then rewrite the prompt. Use for /sharpen. |
| [`show-me-your-work`](./show-me-your-work/SKILL.md) | Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (what, why, evidence, result). Local by default; commit it when a... |
| [`swarm`](./swarm/SKILL.md) | Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration. |
| [`teach`](./teach/SKILL.md) | Explain a body of work plainly so a person actually understands it. Runs the `how` and `why` skills and weaves what they find into one clear explanation. Use for 'teach me... |
| [`technical-writing`](./technical-writing/SKILL.md) | Layered technical-writing standard: Diátaxis structure, Google developer style sentences, STE instruction rules, Global English syntax. Use for /technical-writing or when... |
| [`unslop`](./unslop/SKILL.md) | Cut AI tells from any writing. |
| [`why`](./why/SKILL.md) | Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Discovers available MCPs and queries each evidence... |

## Structure & Usage

Each skill directory is self-contained and follows the standard `SKILL.md` format:

- `SKILL.md`: Frontmatter (`name`, `description`) and actionable agent instructions.
- `references/`, `scripts/`, `examples/`, `resources/`: Optional supporting materials.

### Installing into an Agent Workspace

Copy or symlink/junction the desired skill directories (or the entire collection) into your agent's skills directory (for example, `.agents/skills/` in a repository or your user-level skills folder).

## License

Individual skills may include their own `LICENSE.txt` or license metadata; see each skill directory for details.
