# Senior Architect: Distributed Systems Patterns & Resilience

A practical guide to mission-critical architectural patterns for scalable distributed systems.

---

## 1. Transactional Outbox Pattern

**The Problem:** Dual-write dilemma. Writing to a relational database and publishing to an event broker (Kafka, RabbitMQ) in the same HTTP handler risks inconsistent state if one fails or times out.

**The Solution:** Write the domain entity and an `outbox_events` record within the **same local database transaction**. A background CDC (Change Data Capture like Debezium) or poller worker then reliably publishes outbox records to Kafka with at-least-once delivery guarantees.

```mermaid
sequenceDiagram
    participant App as Application Service
    participant DB as Postgres (Order + Outbox)
    participant Relay as Outbox Relay Worker
    participant Kafka as Event Broker

    App->>DB: BEGIN TRANSACTION
    App->>DB: INSERT INTO orders VALUES (...)
    App->>DB: INSERT INTO outbox_events VALUES (...)
    App->>DB: COMMIT TRANSACTION
    
    Relay->>DB: SELECT * FROM outbox_events WHERE processed = false FOR UPDATE SKIP LOCKED
    Relay->>Kafka: Publish OrderCreatedEvent
    Relay->>DB: UPDATE outbox_events SET processed = true
```

---

## 2. Distributed Transactions: Saga Pattern

Avoid distributed two-phase commit (2PC) locks across microservices. Instead, use a Saga:

### Orchestration vs Choreography
- **Choreography:** Services react to domain events. Best for simple workflows ($\le 3$ services). Risks cyclic dependencies and difficulty reasoning about global state.
- **Orchestration:** A central orchestrator state machine invokes service endpoints and executes compensating transactions on failure (e.g. `RefundPayment` if `Shipment` fails). Recommended for complex workflows.

---

## 3. Resilience Engineering

### 3.1 Circuit Breaker
Prevents cascading failure when a downstream dependency is degraded.
- **Closed:** Normal traffic flows.
- **Open:** Threshold reached (e.g. 50% failures over 10s); calls immediately fail fast with fallback.
- **Half-Open:** Periodically sends canary probe requests to verify downstream recovery.

### 3.2 Bulkhead Pattern
Isolate critical connection pools or thread pools so that degradation in a non-critical feature (e.g. recommendation engine) cannot exhaust web server threads and starve checkout operations.
