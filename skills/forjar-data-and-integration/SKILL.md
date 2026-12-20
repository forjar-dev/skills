---
name: forjar-data-and-integration
description: "Load in any pattern before any question or change about persistence, transactions, concurrency, idempotency, webhooks, duplicate messages, outbox, inbox, event delivery, brokers, caching, read models, projections or schema migrations, even for a one-line question. Its answers often differ from common practice."
---

# Data and integration

Persistence, transaction, concurrency, messaging, caching and migration guarantees hold in every pattern (`plain`, `feature-crud`, `modular`, `hexagonal`). Start with the simplest option that delivers the guarantee and add complexity only on a measured problem.

| Pattern | Where persistence, transactions and handlers live |
|---|---|
| `plain` | The function that reads or writes, receiving the DB/client handle as argument |
| `feature-crud` | `<feature>.queries` (connection or transaction passed from `app.ts`), DB constraints, route or webhook handler |
| `modular` | Module-internal store and transactions behind `modules/<module>/index` |
| `hexagonal` | Adapters in `infrastructure/` behind `domain/` ports (`forjar-hexagonal-architecture`), `UnitOfWork` port or decorator for multi-aggregate transactions, cache as a port decorator in the composition root |

Warning: it is easy to implement these patterns in a way that does not deliver the guarantee they name. Copy the shape and verify the guarantee (see "Guarantees to verify").

## Event delivery and messaging

### Message

A self-describing JSON envelope, the same in every language of the system:

```json
{ "data": { "id": "<eventId>", "type": "acme.shop.user.registered",
            "occurred_on": "<ISO-8601>", "attributes": { "id": "<entityId>", "...": "..." } },
  "meta": {} }
```

- `type` follows `<company>.<area>.<entity>.<fact>` (`<context>.<aggregate>` in `hexagonal`). Only primitives in `attributes`.
- The `eventId` is generated once, when the event is created, and is the idempotency key end to end.

### Topology

- One exchange or topic per business area or context.
- **One queue per consumer/subscriber**, named after the reaction: `acme.notifications.send_welcome_email_on_user_registered`. Its bindings are the names of the events it subscribes to.
- This way each consumer has its own backlog, its own retry state and its own dead letter. A failing consumer does not block the others.
- The topology is generated from the consumer declarations in the code, not maintained by hand.

### Failures and idempotency

- "At least once" delivery, with no guaranteed order. **Every event consumer and incoming webhook handler must be idempotent.**
- A consumer that creates derives the id deterministically from the event or webhook id and treats "already there" as done, not as an error. One that sets a value is naturally safe. One that increments, charges or sends uses an inbox or deduplication key in the same transaction. Tests always include doing nothing on a repeated delivery.
- Retry = republish with a delay and an attempt counter. After N attempts (reference: 3), send to that consumer's dead letter.
- Always acknowledge the message after processing it. The retry is a new message, not a rejection that leaves it blocking the queue.
- If the broker is unavailable when publishing, store the event in a fallback table in the application database and republish it later.
- Messages of the same entity or aggregate that must keep their order: same partition key (the entity/aggregate id).

### Complexity ladder

1. **Synchronous in-memory bus**: enough for a monolith with no resilience requirements and for tests. It guarantees nothing after the save: a subscriber's failure must not fail the caller, and an effect that cannot be lost needs rung 2.
2. **The database as a bus**: a pending-events table with one row per (event, subscriber), consumed with `SELECT ... FOR UPDATE SKIP LOCKED`, a retries column and a dead letter flag. No new infrastructure.
3. **Broker** (RabbitMQ, Kafka, SQS): when volume or isolation demand it.

Do not add a broker before you need it.

## Transactions

- Business logic and domain rules know nothing about transactions.
- A single-write transaction is not enough when an operation reads state before writing or touches several records or aggregates.
- Put the transactional boundary outside the individual queries so read, check and write execute atomically: pass the transaction or connection into queries (`plain`/`feature-crud`/`modular`); in `hexagonal`, invoke a `UnitOfWork` port (`unitOfWork.run(...)`), wrap the use case in a transactional decorator, or open it at the entry point so repositories join transparently.
- If there are synchronous in-process subscribers, their effects join the same transaction: events are deferred and published right before commit. This is the one case where a subscriber's failure aborts the caller: use it only for an effect that must roll back with the write; anything else runs after commit (rung 1) or through rung 2.
- No distributed transactions or two-phase commit. Between systems: outbox plus idempotent consumers.

### Outbox

- The event (or the intent of a side effect, such as sending an email) is inserted into a table **within the same transaction** that writes the state change.
- A relay process reads in batches with locking (`FOR UPDATE SKIP LOCKED`), publishes and deletes.
- It guarantees "at least once". Consumers deduplicate.
- Use it when losing the event or the effect is not acceptable. It is not required for everything.

### Inbox and webhook deduplication

- The consumer or webhook handler inserts `(event_id, consumer_name)` or `webhook_id` with "insert or ignore if it exists" (or checks and records it) **in the same transaction** as the state change. If it already existed, ignore the duplicate without repeating the effect; raise a named conflict error only when a different request or payment conflicts with an already-completed state.

### Alternatives to read-then-write

- A conditional update in a single statement (`UPDATE ... SET stock = stock - n WHERE stock >= n`) instead of read, check and write. Zero rows updated becomes the named business error. The model still checks the invariant.
- Optimistic locking with a `version` column and a named concurrent-modification error.
- Writes that are idempotent by construction (`INSERT ... ON CONFLICT DO NOTHING`, direct delete) so a double click or duplicate webhook is not an error.
- Do not take `SELECT ... FOR UPDATE` in a read helper or hold locks in orchestration code. Prove concurrency safety with a test where two attempts race for the last unit.

## Cache

- HTTP cache first: `Cache-Control`, `s-maxage` for shared caches, `ETag` with a 304 response.
- Application cache wraps the data boundary so business logic and routes do not know it exists (wrap the query function in `feature-crud`/`modular`; in `hexagonal`, inject a decorator of a repository or read port in the composition root).
- The key is derived from the query (id or filter/criteria). The value is JSON of primitives, never the language's native serialization. Explicit TTL.
- **Every write invalidates or updates the key.** A cache wrapper that only caches reads serves stale data until the TTL expires. Decide and document the freshness policy.
- A cache is a well-placed patch, not a substitute for fixing the slow query.

## Read models and projections

Bulk updates that bypass entity logic and reports with aggregations go in a separate read query or class returning DTOs, not in an entity's write repository. Step up one rung only when the previous one hurts:

1. Compose in the query (join).
2. SQL view.
3. Materialized view (if refresh cost is acceptable; triggers hide logic outside code and tests).
4. Projection maintained by event consumers writing to a read store owned by the module or context (eventual consistency by default; in `hexagonal`, it may reuse the same repository port with another adapter).

- Each module or context owns its tables (one schema per context in `hexagonal`). Foreign data is copied through events (ECST), not read across boundaries.
- Events when the consumer needs to react or know history. Snapshots of current state (compacted topic keyed by entity id, delete = null value) or CDC when it only needs latest state. Watch out for read-modify-write counters in projections.

## Database schema

- The schema lives in versioned SQL files in the repository. If the project has no migration tool, reapply it with a reset command.
- Evolution follows `Stage` (see `forjar-workflow`). `prototype`: reset the database. `pre-users`: a direct migration with accepted downtime, no expand-migrate-contract and no compatibility columns. `live`: expand (new nullable column), backfill, contract (`NOT NULL` at the end), with a rollback step. Backfills are idempotent and batched.
- `NOT NULL` by default unless there is a specific reason. `TEXT` with `CHECK` instead of arbitrary lengths. Timestamps with time zone. Simple rules also as `CHECK` (safety net).
- Plural table names for entities. Relationship tables are `singular_plural` (`user_products`). An index on every foreign key that is queried.
- Delete semantics are decided on purpose: cascade for children that belong to the parent, no cascade (and with a data copy) for history.

## Service boundaries

- Gateway at the entry: it validates the token once, a single identity service owns the keys, and migration from the monolith happens endpoint by endpoint.

## Guarantees to verify

Before claiming that something is atomic, idempotent or resilient, check in the code:

- [ ] Does the outbox write use the **same** connection/transaction as the state change? If it opens its own, there is no atomicity.
- [ ] Does the inbox or webhook handler write inside the transaction where the `event_id` or `webhook_id` was recorded?
- [ ] Does the relay or consumer delete only what it processed successfully? What happens with a message it cannot deserialize?
- [ ] Do the event serializer and deserializer round-trip across all the languages of the system?
- [ ] Does the cache wrapper invalidate on every write?
- [ ] Does all SQL use bound parameters, including fallback paths and query/criteria converters?
- [ ] Is the connection taken per request or from the pool, and not pinned at module level?
- [ ] Is every consumer and webhook handler idempotent against a duplicate and against an out-of-order delivery?
