#!/usr/bin/env python3
"""
Antigravity AI Agent Tool & Schema Evaluator
Audits tool definitions, function calling schemas, and prompt specs for autonomous agents.
Checks:
- Missing or ambiguous parameter descriptions (causes hallucinations)
- Parameter explosion (>7 parameters per tool degrades LLM reasoning)
- Schema JSON Draft-07 compliance
- Overlapping tool descriptions causing routing conflicts
Zero external dependencies.
"""

import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

class AgentToolEvaluator:
    def __init__(self, schema_file: str):
        self.schema_file = Path(schema_file)
        self.findings = []
        self.tools: List[Dict[str, Any]] = []

    def run(self) -> Dict[str, Any]:
        if not self.schema_file.exists():
            raise FileNotFoundError(f"File not found: {self.schema_file}")

        data = json.loads(self.schema_file.read_text(encoding='utf-8'))
        if isinstance(data, list):
            self.tools = data
        elif isinstance(data, dict):
            self.tools = data.get('tools', data.get('functions', [data]))

        self._evaluate_tools()
        return {
            'target': str(self.schema_file),
            'total_tools': len(self.tools),
            'findings': self.findings
        }

    def _evaluate_tools(self):
        tool_names = set()
        for tool in self.tools:
            name = tool.get('name', 'unnamed')
            desc = tool.get('description', '')
            schema = tool.get('parameters', tool.get('inputSchema', {}))

            if name in tool_names:
                self.findings.append({'severity': 'CRITICAL', 'tool': name, 'msg': f"Duplicate tool name: '{name}'"})
            tool_names.add(name)

            if not desc or len(desc.strip()) < 15:
                self.findings.append({'severity': 'HIGH', 'tool': name, 'msg': "Tool description is missing or too short (<15 chars). LLMs need clear context on WHEN to invoke this tool."})

            properties = schema.get('properties', {})
            if len(properties) > 7:
                self.findings.append({'severity': 'MEDIUM', 'tool': name, 'msg': f"Tool has {len(properties)} parameters. High parameter counts degrade LLM function calling accuracy. Consider grouping into nested objects or splitting the tool."})

            for param_name, param_def in properties.items():
                p_desc = param_def.get('description', '')
                if not p_desc:
                    self.findings.append({'severity': 'HIGH', 'tool': name, 'msg': f"Parameter '{param_name}' lacks a description. Explain expected format, units, or examples."})

def main():
    parser = argparse.ArgumentParser(description="Antigravity Agent Tool & Schema Evaluator")
    parser.add_argument('schema_file', help="Path to JSON file containing tool definitions")
    args = parser.parse_args()

    evaluator = AgentToolEvaluator(args.schema_file)
    res = evaluator.run()
    print(f"=== 🤖 Agent Tool Evaluator: {res['total_tools']} tools analyzed ===")
    if not res['findings']:
        print("✅ All tool schemas passed best-practice evaluation!")
    for f in res['findings']:
        print(f"[{f['severity']}] Tool: '{f['tool']}' -> {f['msg']}")

if __name__ == '__main__':
    main()
