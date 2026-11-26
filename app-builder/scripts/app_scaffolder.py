#!/usr/bin/env python3
"""
Antigravity App Builder & Project Scaffolder
Generates structured project directories and boilerplate starter files
for 5 core application archetypes (Next.js fullstack/SaaS, FastAPI, Express, React Native).
Standard library only for zero-dependency execution.
"""

import sys
import json
import argparse
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

TEMPLATES_CATALOG = {
    'nextjs-fullstack': {
        'desc': 'Next.js 16 App Router, Prisma ORM, Server Actions, TypeScript, Tailwind CSS',
        'dirs': ['src/app/(auth)/login', 'src/app/(dashboard)', 'src/app/api', 'src/features/auth', 'src/shared/components/ui', 'src/server/db', 'prisma', 'public'],
        'pkg': {
            "name": "nextjs-fullstack-app",
            "version": "0.1.0",
            "private": True,
            "scripts": { "dev": "next dev", "build": "next build", "start": "next start" },
            "dependencies": { "next": "^16.0.0", "react": "^19.0.0", "react-dom": "^19.0.0", "@prisma/client": "^6.0.0", "zod": "^3.23.0" }
        }
    },
    'nextjs-saas': {
        'desc': 'Next.js 16 SaaS with Stripe billing, Better Auth / Clerk, multi-tenancy, and dashboard',
        'dirs': ['src/app/(auth)', 'src/app/(dashboard)/billing', 'src/app/(dashboard)/settings', 'src/app/api/auth/[...all]', 'src/features/billing', 'src/features/subscriptions', 'src/shared/components/ui', 'src/server/stripe', 'prisma'],
        'pkg': {
            "name": "nextjs-saas-starter",
            "version": "0.1.0",
            "private": True,
            "scripts": { "dev": "next dev", "build": "next build", "start": "next start" },
            "dependencies": { "next": "^16.0.0", "react": "^19.0.0", "react-dom": "^19.0.0", "better-auth": "^1.0.0", "@prisma/client": "^6.0.0", "stripe": "^16.0.0", "zod": "^3.23.0" }
        }
    },
    'python-fastapi': {
        'desc': 'Python 3.12+ FastAPI, Pydantic V2, SQLAlchemy 2.0 Async, Alembic migrations',
        'dirs': ['app/api/v1/endpoints', 'app/core', 'app/models', 'app/schemas', 'app/services', 'app/db', 'alembic', 'tests'],
        'is_python': True
    },
    'express-api': {
        'desc': 'TypeScript Express 5.x REST API, Clean Architecture, Zod validation, JWT auth',
        'dirs': ['src/controllers', 'src/services', 'src/repositories', 'src/middlewares', 'src/dtos', 'src/config', 'tests'],
        'pkg': {
            "name": "express-api-service",
            "version": "0.1.0",
            "scripts": { "dev": "tsx watch src/index.ts", "build": "tsc" },
            "dependencies": { "express": "^5.0.0", "zod": "^3.23.0", "cors": "^2.8.5", "helmet": "^7.1.0" }
        }
    },
    'react-native-app': {
        'desc': 'Expo Router, React Native, TypeScript, Zustand, Tamagui / NativeWind',
        'dirs': ['app/(tabs)', 'app/(auth)', 'components/ui', 'hooks', 'store', 'constants', 'services'],
        'pkg': {
            "name": "expo-mobile-app",
            "version": "1.0.0",
            "scripts": { "start": "expo start", "android": "expo run:android", "ios": "expo run:ios" },
            "dependencies": { "expo": "~52.0.0", "react-native": "0.76.0", "zustand": "^5.0.0" }
        }
    }
}

def scaffold_project(template_name: str, target_dir: Path):
    if template_name not in TEMPLATES_CATALOG:
        print(f"Error: Unknown template '{template_name}'. Available: {list(TEMPLATES_CATALOG.keys())}")
        sys.exit(1)

    tmpl = TEMPLATES_CATALOG[template_name]
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"🚀 Scaffolding project from template: '{template_name}'")
    print(f"📁 Destination: {target_dir.resolve()}")
    print(f"ℹ️ {tmpl['desc']}\n")

    for d in tmpl.get('dirs', []):
        (target_dir / d).mkdir(parents=True, exist_ok=True)
        print(f"  📁 Created: {d}/")

    if tmpl.get('is_python'):
        pyproject = target_dir / 'pyproject.toml'
        pyproject.write_text("""[project]
name = "fastapi-service"
version = "0.1.0"
description = "FastAPI service scaffolded by Antigravity App Builder"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.30.0",
    "pydantic>=2.8.0",
    "sqlalchemy>=2.0.30",
    "httpx>=0.27.0"
]
""", encoding='utf-8')
        print("  📄 Created: pyproject.toml")
    elif 'pkg' in tmpl:
        pkg_file = target_dir / 'package.json'
        pkg_file.write_text(json.dumps(tmpl['pkg'], indent=2), encoding='utf-8')
        print("  📄 Created: package.json")

    readme = target_dir / 'README.md'
    readme.write_text(f"""# {template_name.replace('-', ' ').title()}

Scaffolded using Google Antigravity `app-builder` skill.

## Getting Started
- Review and configure `.env.example`
- Install dependencies
- Start development server
""", encoding='utf-8')
    print("  📄 Created: README.md")

    env_example = target_dir / '.env.example'
    env_content = "# Environment Variables\nNODE_ENV=development\nPORT=3000\nDATABASE_URL=postgresql://user:pass@localhost:5432/dbname\n"
    if template_name == 'nextjs-saas':
        env_content += 'BETTER_AUTH_SECRET=\nBETTER_AUTH_URL="http://localhost:3000"\n'
    env_example.write_text(env_content, encoding='utf-8')
    print("  📄 Created: .env.example")

    print("\n✨ Scaffolding complete! Follow Antigravity guidelines for rich aesthetics, dark mode, and responsive layout.")

def main():
    parser = argparse.ArgumentParser(description="Antigravity Application Builder & Scaffolder")
    parser.add_argument('template', nargs='?', default='nextjs-fullstack', choices=list(TEMPLATES_CATALOG.keys()), help="Template archetype")
    parser.add_argument('--output-dir', '-o', default='.', help="Destination directory")
    parser.add_argument('--list', '-l', action='store_true', help="List all available templates")
    args = parser.parse_args()

    if args.list:
        print("=== 📦 Available Application Templates ===")
        for name, data in TEMPLATES_CATALOG.items():
            print(f"- {name:<18} : {data['desc']}")
        return

    scaffold_project(args.template, Path(args.output_dir))

if __name__ == '__main__':
    main()
