---
name: senior-architect
description: >-
  Enterprise and distributed systems architecture skill. Guides high-level system design, modular monolith vs microservices decomposition, event-driven architectures (Kafka/RabbitMQ), transactional outbox patterns, distributed sagas, circuit breakers, scalability tiering, and Architecture Decision Records (ADRs). Activate when designing system architectures, decomposing monoliths into services, planning event-driven pipelines, evaluating CAP theorem trade-offs, or writing formal ADRs.
---

# Senior Architect Skill for Antigravity IDE

Strategic system architecture and distributed engineering toolkit tailored for Google Antigravity IDE. Guides system decomposition, resiliency, scalability, and documentation of architectural decisions.

---

## 1. Automated Architecture Decision Record Tool

Generate standardized Markdown ADRs adhering to the MADR specification:

```bash
# Generate a new Architecture Decision Record
python ~/.gemini/config/skills/senior-architect/scripts/adr_generator.py "Adopt Transactional Outbox with Kafka" --number 1 --output-dir docs/adr
```

---

## 2. In-Depth Reference Documentation

- [Distributed Systems Patterns & Resilience](./references/distributed_systems_patterns.md): Transactional Outbox pattern, Saga Orchestration vs Choreography, Circuit Breakers, Bulkheads, and dual-write hazard prevention.

---

## 3. Core Architectural Tenets

1. **Default to Modular Monolith First:** Do not prematurely decompose systems into microservices before domain boundaries stabilize. Microservices add network latency, distributed transaction complexity, and deployment overhead.
2. **Solve the Dual-Write Dilemma:** Never write to an SQL database and publish to a message broker in the same uncommitted block. Enforce the **Transactional Outbox** or CDC pattern.
3. **Design for Failure (Blast Radius Containment):** Every external call must have a strict timeout, retry budget with exponential backoff and jitter, and a circuit breaker.
4. **Document Decisions in ADRs:** Every significant architectural pivot (database selection, communication protocol, security framework) must be recorded in version control as an ADR.

---

## 4. Antigravity Architecture Workflow

1. **Requirements & SLA Discovery:** Define availability targets (99.9% vs 99.99%), p99 latency constraints, data volume, and read-to-write ratios.
2. **Component & Topology Modeling:** Produce clear Mermaid diagrams visualizing data flow, sync vs async boundaries, and failure isolation perimeters.
3. **Produce Decision Records:** Generate formal ADRs using [`adr_generator.py`](./scripts/adr_generator.py).
