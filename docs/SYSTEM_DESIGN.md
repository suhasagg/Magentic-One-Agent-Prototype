# Principal+ system design
Control plane: API -> auth/tenant -> durable LangGraph -> Orchestrator -> Task Ledger / Progress Ledger -> dispatch.
Data plane: separately isolated Browser, File and Code/Terminal workers. Production workers communicate through an
authenticated queue/RPC layer, have per-task capability tokens, and return evidence/artifact references rather than
arbitrary privileged handles.

Durability: PostgreSQL LangGraph checkpointer, immutable task events, object storage for artifacts, search index for
evidence, Redis only for ephemeral leases/rate limits. External mutations use idempotency keys and transactional outbox.
Multi-region: thread home-region + fencing epoch prevents split-brain execution; read artifacts may replicate globally.
Reliability: deadlines, retry budgets, jitter, circuit breakers, bulkheads, DLQ, deterministic replay boundaries.
Observability: OTel traces keyed by tenant/thread/step/agent/tool, token/cost metrics, tool latency, stalls/replans,
approval latency, sandbox violations and final verification quality.
