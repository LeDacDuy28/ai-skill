#!/usr/bin/env python3
"""
Antigravity Architecture Decision Record (ADR) Generator
Generates Markdown ADRs adhering to the MADR (Markdown Architectural Decision Records) standard.
Includes context, decision drivers, considered options, trade-off matrix, and Mermaid diagrams.
Zero external dependencies.
"""

import sys
import argparse
from datetime import date
from pathlib import Path

ADR_TEMPLATE = '''# ADR-{number:04d}: {title}

- **Status:** Proposed <!-- Proposed | Accepted | Rejected | Superseded -->
- **Date:** {date_str}
- **Architect:** Antigravity Engineering Pair

---

## Context and Problem Statement

{context}

---

## Decision Drivers

- Performance and latency requirements (e.g. p99 < 100ms)
- Operational complexity and team maintenance cognitive load
- Fault tolerance and graceful failure isolation
- Cost efficiency and infrastructure scaling boundaries

---

## Considered Options

1. **Option 1:** {option_1}
2. **Option 2:** {option_2}

---

## Decision Outcome

Chosen option: **{chosen_option}**, because it best satisfies the primary decision drivers while minimizing architectural complexity.

### Positive Consequences
- Positive consequence 1
- Positive consequence 2

### Negative Consequences & Trade-offs
- Trade-off / overhead 1
- Mitigation strategy for downside

---

## Architecture Diagram

```mermaid
graph LR
    Client --> Gateway[API Gateway / Ingress]
    Gateway --> Service[Core Service Layer]
    Service --> DB[(Primary Datastore)]
    Service -.-> Cache[(Distributed Cache)]
```
'''

def main():
    parser = argparse.ArgumentParser(description="Antigravity ADR Generator")
    parser.add_argument('title', help="Title of architectural decision (e.g. 'Adopt Kafka for Event-Driven Billing')")
    parser.add_argument('--number', '-n', type=int, default=1, help="ADR sequence number")
    parser.add_argument('--output-dir', '-o', default='docs/adr', help="Destination directory")
    args = parser.parse_args()

    slug = args.title.lower().replace(' ', '-').replace('/', '-')
    filename = f"{args.number:04d}-{slug}.md"
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target_path = out_dir / filename

    content = ADR_TEMPLATE.format(
        number=args.number,
        title=args.title,
        date_str=date.today().isoformat(),
        context="Describe the context, technical constraints, and business forces leading to this architectural choice.",
        option_1="Primary candidate approach",
        option_2="Alternative approach",
        chosen_option="Option 1"
    )

    target_path.write_text(content, encoding='utf-8')
    print(f"✅ Generated ADR: {target_path}")

if __name__ == '__main__':
    main()
