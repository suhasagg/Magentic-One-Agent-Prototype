# Magentic-Inspired Production Multi-Agent System

## Why this architecture
Magentic-One publicly describes an Orchestrator plus WebSurfer, FileSurfer, Coder and ComputerTerminal. The Orchestrator
maintains a Task Ledger, updates a Progress Ledger after delegated work, and replans when progress stalls. This repository
implements those ideas with LangGraph as the durable workflow state machine.

## Runtime architecture
```text
                       User/API
                          |
                    Auth + Tenant
                          |
                    LangGraph thread
                          |
                    ORCHESTRATOR
                 / plan / dispatch \
                v                  v
          TASK LEDGER       PROGRESS LEDGER
                |                  |
       +--------+--------+---------+--------+
       |                 |                  |
   WebSurfer         FileSurfer           Coder
       |                 |                  |
 Browser sandbox    Workspace sandbox   Artifact writer
       \                 |                  /
        \                |                 /
                  ComputerTerminal
                  isolated executor
                         |
                       REVIEW
                  success / failure
                         |
              stall? -> REPLAN -> dispatch
                         |
                      VERIFY
                         |
                    final result
```

## Orchestrator
`agents/orchestrator.py` owns decomposition, dependency-aware dispatch, progress accounting and replanning. Planning can
use structured model output (`Step` objects). The ledger—not free-form chat—is the source of workflow truth.

## Task Ledger
The Task Ledger stores goal, constraints, typed steps, dependencies, status, attempts, results and evidence references.
A step becomes runnable only after its dependencies complete. In production, persist graph checkpoints to PostgreSQL and
write immutable workflow events for forensic replay.

## Progress Ledger
The Progress Ledger tracks completed/failed work, accumulated facts, the last delegated agent and stall count. Two
consecutive failures trigger replanning in the reference graph. Real systems use richer progress scoring and budgets.

## WebSurfer
`agents/websurfer.py` delegates browsing to `tools/browser.py`. Playwright runs Chromium and extracts bounded page text.
The URL passes SSRF checks before navigation. Production browser workers should be isolated from the control plane and
use domain/egress policy, download quarantine, malware scanning and prompt-injection defenses. Browser content is data,
never authorization.

## FileSurfer
`agents/filesurfer.py` uses a workspace-rooted FileTool. Canonical path resolution prevents `../` escapes. Production
file preview should parse PDFs/Office/images in sandboxed conversion workers and attach provenance/hash metadata.

## Coder
`agents/coder.py` uses structured model output and writes generated artifacts only through the gated FileTool. It does
not receive infrastructure secrets. Code generation and code execution are intentionally separated.

## ComputerTerminal
`agents/terminal_agent.py` proposes one command; ToolGateway applies policy and requires human approval before execution.
The included local executor makes the repository runnable, but the production boundary is explicit: execute generated
code in disposable containers/microVMs, not in the API/control-plane process.

## Tool Gateway and human approval
`tools/gateway.py` is the authority boundary. Destructive/mutating capabilities call LangGraph `interrupt()`. The API
resumes the same durable thread with `Command(resume=...)`. This matches the durable human-in-the-loop execution model:
the graph pauses, checkpoints, and later resumes with reviewer input.

## Replanning
After every specialist result, the Orchestrator updates the Progress Ledger. Failed work increments stall count. At the
threshold, failed retryable steps are returned to pending state and the Task Ledger revision increments. Production
systems can ask a reasoning model to create a genuinely different plan while preserving completed evidence.

## Verification
The Verifier checks completion and evidence/artifact counts. A production verifier should independently evaluate:
goal satisfaction, evidence support, artifact validity, security/policy compliance, citation validity, tests and
unresolved assumptions. It should not simply trust the worker that produced the answer.

## Persistence
The runnable default uses `InMemorySaver`. For production configure LangGraph's PostgreSQL checkpointer. Every API run
has a stable `thread_id`; this is the pointer used to resume approvals and long-running work. Do not store credentials
inside graph state.

## Security model
See `docs/SECURITY.md`. Important boundaries: model != authorization engine; web != trusted; retrieved file != trusted;
generated code != safe; terminal != control plane. Use least-privilege capability tokens, isolated workers, tenant
scoping, egress policy, immutable audit, artifact hashes, secret broker, human approval and kill switches.

## Distributed production topology
```text
Global API / WAF
      |
Thread router -------- PostgreSQL checkpoints
      |                        |
Orchestrator pods ---- workflow/event log
      |
Kafka / authenticated work queues
 |          |          |          |
Browser   File      Coder     Terminal
workers   workers    workers    microVM pool
 |          |          |          |
egress    object     artifact    no secrets /
proxy     storage     store      deny egress
```
Use a home-region and fencing epoch per thread so failover cannot create two active executors. External mutations require
idempotency keys. Publish side effects using transactional outbox/event patterns.

## Observability and SLOs
Trace request -> graph node -> agent -> tool -> provider. Record p50/p95/p99 latency, model tokens/cost, step success,
stall/replan rate, approval latency, browser failures, sandbox violations, evidence coverage and verifier failures.
Define SLOs independently for control-plane acceptance, worker dispatch, browser completion and artifact persistence.

## Framework strategy
LangGraph is the workflow/durability core here. AutoGen is optional because Microsoft's current repository marks it
maintenance mode and recommends Microsoft Agent Framework for new users. If your organization standardizes on Microsoft
Agent Framework, preserve these domain contracts and move specialist-agent runtime/adapters behind that framework rather
than coupling business state to one agent SDK.

## Running
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
playwright install chromium
pytest
uvicorn magentic.api.main:app --reload
```
With an LLM:
```python
from magentic.providers.model import openai_model
from magentic.core.graph import build
graph = build(llm=openai_model(), workspace="/workspace")
```

## Code reading order
1. `core/models.py` — state, steps and ledgers.
2. `agents/orchestrator.py` — planning/dispatch/review/replan.
3. `core/graph.py` — complete LangGraph state machine.
4. `tools/gateway.py` — deterministic capability boundary.
5. `security/policy.py` — terminal + egress policy.
6. `agents/websurfer.py` / `tools/browser.py`.
7. `agents/filesurfer.py` / `tools/files.py`.
8. `agents/coder.py`.
9. `agents/terminal_agent.py` / `tools/terminal.py`.
10. `agents/verifier.py`.
11. `api/main.py` — start/resume durable threads.
12. `docs/SYSTEM_DESIGN.md` and `docs/SECURITY.md`.

## Questions
Why use a workflow graph rather than agent-to-agent free-form chat? Why maintain two ledgers? What is the replay boundary?
How do LangGraph interrupts interact with idempotency? How do you stop SSRF and file path traversal? Why isolate browser
and terminal workers? How do you prevent prompt-injected web pages from acquiring capabilities? How do you detect a
stalled plan? How does failover avoid duplicate execution? How are artifacts/evidence versioned? What is your SLO when
the browser provider is down? Which state can be replayed deterministically and which external actions cannot?

A production autonomous-agent platform is a distributed workflow/security system containing probabilistic reasoning,
not merely five LLM prompts.
