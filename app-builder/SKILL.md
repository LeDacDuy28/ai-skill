---
name: app-builder
description: >-
  Master application building and scaffolding orchestrator for Google Antigravity IDE. Analyzes natural language project requests, selects optimal tech stacks (Next.js, FastAPI, Express, React Native, Nuxt, Flutter), scaffolds feature-based directory architectures, coordinates subagents, and generates production-ready starter applications. Activate when starting a new application from scratch, scaffolding fullstack projects, designing tech stacks, or planning end-to-end web/mobile builds.
---

# App Builder - Application Scaffolding & Architecture Orchestrator

The master project builder for Google Antigravity IDE. Analyzes product requirements, determines the optimal tech stack, scaffolds clean modular directory structures, and coordinates fullstack implementation workflows.

---

## 1. Automated Scaffolding Tool

Quickly scaffold new project archetypes with zero dependencies:

```bash
# List all supported application templates
python ~/.gemini/config/skills/app-builder/scripts/app_scaffolder.py --list

# Scaffold a Next.js Fullstack or SaaS starter
python ~/.gemini/config/skills/app-builder/scripts/app_scaffolder.py nextjs-fullstack --output-dir ./my-app
python ~/.gemini/config/skills/app-builder/scripts/app_scaffolder.py nextjs-saas --output-dir ./my-saas

# Scaffold a Python FastAPI service
python ~/.gemini/config/skills/app-builder/scripts/app_scaffolder.py python-fastapi --output-dir ./backend
```

---

## 2. In-Depth Reference Guides & Documentation

Consult the specialized architectural documentation in this skill folder:

- [Project Type Detection](./project-detection.md): Keyword matrix and decision criteria for web, mobile, CLI, desktop, and API projects.
- [Tech Stack Selection Guide](./tech-stack.md): Modern 2026 tech stack recommendations (Next.js 16, React 19, Tailwind v4, Prisma/Drizzle, Supabase, Better Auth).
- [Project Scaffolding Architecture](./scaffolding.md): Feature-based directory structures (`src/features/*`), Server/Client separation, and thin route handlers.
- [Feature Building & Error Handling](./feature-building.md): Incremental feature development pipeline and graceful failure boundaries.
- [Agent Coordination Pipeline](./agent-coordination.md): Multi-step execution order and subagent delegation strategies.
- [Templates Directory](./templates/SKILL.md): 13 complete project template specifications.

---

## 3. Supported Archetypes & Templates (13)

| Template | Tech Stack | Target Use Case |
| :--- | :--- | :--- |
| [nextjs-fullstack](./templates/nextjs-fullstack/TEMPLATE.md) | Next.js 16 + Prisma + Tailwind | Full-stack web applications |
| [nextjs-saas](./templates/nextjs-saas/TEMPLATE.md) | Next.js 16 + Stripe + Better Auth | Multi-tenant SaaS products |
| [nextjs-static](./templates/nextjs-static/TEMPLATE.md) | Next.js + Framer Motion | High-converting landing pages |
| [nuxt-app](./templates/nuxt-app/TEMPLATE.md) | Nuxt 4 + Pinia + Vue | Vue full-stack applications |
| [express-api](./templates/express-api/TEMPLATE.md) | Express 5 + TypeScript + Zod | Clean Architecture REST APIs |
| [python-fastapi](./templates/python-fastapi/TEMPLATE.md) | FastAPI + Pydantic V2 + SQLAlchemy | High-performance Python microservices |
| [react-native-app](./templates/react-native-app/TEMPLATE.md) | Expo Router + Zustand | iOS & Android mobile apps |
| [flutter-app](./templates/flutter-app/TEMPLATE.md) | Flutter + Riverpod | Cross-platform native mobile apps |
| [electron-desktop](./templates/electron-desktop/TEMPLATE.md) | Electron + React + TypeScript | Cross-platform desktop apps |
| [chrome-extension](./templates/chrome-extension/TEMPLATE.md) | Manifest V3 + TypeScript | Browser extensions |
| [cli-tool](./templates/cli-tool/TEMPLATE.md) | Node.js + Commander / Python Typer | Developer CLI tools |
| [monorepo-turborepo](./templates/monorepo-turborepo/TEMPLATE.md) | Turborepo + pnpm workspaces | Multi-package fullstack monorepos |
| [astro-static](./templates/astro-static/TEMPLATE.md) | Astro + Markdown/MDX | Content-driven sites & blogs |

---

## 4. Antigravity Web Design Excellence Standards

When generating user interfaces, adhere strictly to Antigravity design requirements:
1. **Rich Aesthetics:** Use tailored dark modes, glassmorphism, subtle micro-animations, and vibrant accents. Avoid plain default colors.
2. **Modern Typography:** Import Google Fonts (Inter, Roboto, or Outfit) rather than browser defaults.
3. **No Placeholders:** If an image or asset is required, generate working demonstrations or use SVG illustrations. Never leave empty broken boxes.
4. **Unique Interactive IDs:** Ensure all interactive buttons and inputs have unique, descriptive IDs for browser subagent testing.

---

## 5. End-to-End Orchestration Workflow

```mermaid
graph TD
    A[Step 1: Parse User Request<br/>Determine project category & scope] --> B[Step 2: Select Tech Stack<br/>Consult tech-stack.md & project-detection.md]
    B --> C[Step 3: Scaffold Architecture<br/>Run app_scaffolder.py or generate directory skeleton]
    C --> D[Step 4: Implement Core Foundations<br/>Database schema, auth guards, base design tokens]
    D --> E[Step 5: Feature-Driven Implementation<br/>Build feature modules in src/features/]
    E --> F[Step 6: Polish & Verify<br/>Run linting, tests, and start local dev server]
```
