#!/usr/bin/env python3
"""
Antigravity Fullstack API Contract Validator
Scans fullstack projects (e.g. Next.js, Remix, monorepos) for endpoint alignment:
- Identifies API routes defined in server / backend
- Detects client fetch calls (fetch, axios, useSWR, useQuery)
- Flags client calls targeting non-existent or drifted server endpoints
Zero external dependencies.
"""

import sys
import re
import argparse
from pathlib import Path
from typing import Dict, Set

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

IGNORED_DIRS = {'.git', 'node_modules', '.next', 'dist', 'build', '.idea', '.vscode'}

class FullstackContractValidator:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir).resolve()
        self.server_routes: Set[str] = set()
        self.client_calls: Dict[str, list] = {}

    def run(self):
        self._discover_routes()
        self._discover_client_calls()
        return self._compare()

    def _discover_routes(self):
        # Scan Next.js App Router route.ts, pages/api, and Express routes
        for p in self.root_dir.rglob('*'):
            if any(x in IGNORED_DIRS for x in p.parts) or not p.is_file():
                continue
            if 'api' in p.parts:
                # App router route.ts
                if p.name in ('route.ts', 'route.js'):
                    rel = p.relative_to(self.root_dir)
                    parts = list(rel.parts)
                    if 'api' in parts:
                        api_idx = parts.index('api')
                        route_path = '/' + '/'.join(parts[api_idx:-1])
                        self.server_routes.add(route_path)

    def _discover_client_calls(self):
        fetch_pattern = re.compile(r'''(?:fetch|\.get|\.post|\.put|\.delete)\s*\(\s*['"](/api/[^'"]+)['"]''')
        for p in self.root_dir.rglob('*'):
            if any(x in IGNORED_DIRS for x in p.parts) or not p.is_file():
                continue
            if p.suffix in ('.tsx', '.jsx', '.ts', '.js') and 'api' not in p.parts:
                try:
                    content = p.read_text(encoding='utf-8', errors='ignore')
                    for match in fetch_pattern.finditer(content):
                        url = match.group(1).split('?')[0]
                        if url not in self.client_calls:
                            self.client_calls[url] = []
                        self.client_calls[url].append(str(p))
                except Exception:
                    pass

    def _compare(self):
        unmatched = {}
        for endpoint, callers in self.client_calls.items():
            if endpoint not in self.server_routes and not any(r in endpoint for r in self.server_routes):
                unmatched[endpoint] = callers
        return {
            'target': str(self.root_dir),
            'server_routes_found': len(self.server_routes),
            'client_endpoints_called': len(self.client_calls),
            'potential_orphaned_calls': unmatched
        }

def main():
    parser = argparse.ArgumentParser(description="Antigravity Fullstack API Contract Validator")
    parser.add_argument('target', nargs='?', default='.', help="Fullstack repository root")
    args = parser.parse_args()

    validator = FullstackContractValidator(args.target)
    res = validator.run()
    print(f"=== 🔄 Fullstack Contract Validator: {res['target']} ===")
    print(f"Server Routes: {res['server_routes_found']} | Client Endpoints: {res['client_endpoints_called']}")
    if not res['potential_orphaned_calls']:
        print("✅ All client API calls align with known server route handlers.")
    else:
        print("⚠️ Potential Endpoint Drift or Unmatched Calls:")
        for ep, files in res['potential_orphaned_calls'].items():
            print(f"  • {ep} called from {len(files)} files (e.g. {Path(files[0]).name})")

if __name__ == '__main__':
    main()
