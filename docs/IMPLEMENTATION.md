# CrashLab design baseline v1
Local-first application resilience and business correctness testing. SafeChange: HTTP schema mutations; SyncLab: concurrent/duplicate operations; DependencyZero: TCP/HTTP faults. Shared deterministic contract evaluator, evidence timeline, bounded Failure Explorer and portable Failure Capsules. Replay is best-effort, not arbitrary deterministic simulation.

## Architecture
Angular/Material frontend, FastAPI control plane, PostgreSQL/SQLAlchemy/Alembic, separate host-side worker with durable leased jobs, Docker Compose isolated test apps, Toxiproxy and programmable HTTP proxy, HTTPX workloads, SSE events, Typer CLI. Optional structured AI proposals require approval. No production execution. Read-only approved DB queries; allowlisted destinations, no redirects to unapproved hosts, quotas, redaction, safe capsule imports, cleanup/quarantine. Execution status separate from verdict; unverified fault or failed assertion evaluation is inconclusive. Baseline failures are not fault-induced failures.

## Milestones
1. Scaffold and schema tests. 2. Project/contract/experiment APIs and migrations. 3. Worker lease, sandbox reset and cleanup feasibility spike. 4. Real TCP/HTTP fault adapters and observed evidence. 5. Contract evaluator. 6. Three engines. 7. Timeline and capsule replay. 8. Angular studio. 9. Bounded single/pairwise explorer. 10. Optional AI and CI regression. 11. Checkout and wallet benchmarks. 12. Security and usability. 13. Demo and submission.

## Acceptance
Each milestone requires tests and documentation. Benchmark seeded defects: duplicate payment, negative inventory, orphan payment, unreleased reservation, lost update, duplicate webhook, out-of-order corruption, missing API field, double debit, inconsistent ledger. Targets (not results): 90% detection, 95% replay on defined benchmark, 85% core coverage, sample onboarding under five minutes. Compare faulty and corrected controls. Default run 120s, concurrency 20, one active run, max two faults, exploration 24 scenarios/15 minutes. Competition deadline unverified. License undecided.

## References for further verification
https://antithesis.com/docs/ ; https://github.com/Shopify/toxiproxy ; https://github.com/chaos-mesh/chaos-mesh ; https://docs.steadybit.com/ ; https://wiremock.org/docs/ . Developer requests to investigate: Toxiproxy issues 647, 641, 518, 447, 414. Do not claim uniqueness or demand without evidence.

## Control plane and execution states

Project-scoped endpoints live under `/api/v1/projects/{project_id}`. POST to
`/experiments` and `/contracts` to create immutable definitions. GET either
collection with `limit` and `offset`. POST
`/experiments/{experiment_id}/runs` with a matching project's
`contract_id` to persist a run with an immutable snapshot of both definitions.
GET `/runs` for history or `/runs/{run_id}` for a single run. POST
`/runs/{run_id}/cancel` to cancel a queued run or request cancellation of
a running one. FastAPI serves the request and response schemas at `/docs`.

Run transitions are queued to running, queued to cancelled, or running to
completed, cancelled, or error. Execution status and business verdict are
independent. PostgreSQL serializes claims using a transaction-scoped advisory
lock. Claims use FIFO order with an ID tie-breaker, a fencing token, and a
lease that exceeds the workload deadline. Expired leases make the run
inconclusive. The checkout uses per-run process memory and an ephemeral loopback HTTP
listener. An expired worker leaves no persistent fixture resources. The worker
polls for cancellation every 200 ms while running and closes the fixture on
exit. A cancellation request recorded before finalization wins over the
workload verdict.

The checkout worker only sends fixed paths to its own loopback port with proxy
environment variables and redirects disabled. One eligible fault can be applied
to its order route for the workload. Missing-field, type-change and malformed
JSON mutations affect the HTTP response. Latency delays service processing and
a timeout causes the client deadline to expire. A service-side observation
confirms the handler reached the fault. The runtime returns inconclusive when
an advertised fault was never reached.

External fixture execution requires a different lifecycle. Resolve names
against an operator-owned registry and allocate an isolated test network.
Persist resource IDs before applying faults and correlate observation events
with fault activation. Cleanup must run on normal completion, failure and
cancellation. Reconcile resources on worker restart and quarantine on
unverified cleanup. Keep raw target responses and credentials out of evidence.

## Evidence and portable fixture replay

`GET /runs/{run_id}/events` emits queued, running and finished state
transitions as SSE events. IDs 1–3 enable reconnect using `Last-Event-ID`.
The stream ends at a terminal status. `GET /runs/{run_id}/evidence` returns
the handler hit count, HTTP counts and ordered assertion results recorded
with completion. User-defined names and raw target bodies are omitted.

`GET /runs/{run_id}/capsule` exports a completed checkout run as version 1
JSON. It preserves the fixture configuration and supported numeric,
boolean or null assertions, and replaces display names with fixed labels.
`POST /capsules/import` accepts up to 16 KiB of JSON and creates immutable
definitions in the requested project. It does not store imported evidence
as a measurement. Replay uses the usual run endpoint with the two returned
IDs. No external paths, hosts, credentials or archive extraction are used.

## Fixture contracts and workloads

Experiment submissions use a named built-in fixture. Checkout compatibility
runs issue 1–20 requests against an ephemeral order service. The HTTP fault
proxy uses a distinct loopback listener and forwards only fixed order and
observation paths. It can remove the accepted field, change its type, emit
invalid JSON, delay responses, time out requests, or return HTTP 503.
A dedicated Toxiproxy process provides a real TCP reset. The worker verifies
the upstream before and after the TCP experiment and confirms proxy removal.

The business scenario catalog pairs named workloads with expected observations.
Checkout checks payment uniqueness, inventory non-negativity, order/payment
consistency, reservation release, concurrent restock conservation, webhook
idempotency, and event ordering. Wallet checks balance conservation and agreement
between ledger entries and balances. Corrected and seeded runs use the same
request schedule. The samples run over real HTTP with per-run in-memory
application state.

The contract is a bounded conjunction of scalar assertions over actual fixture
state. Steps use exact types for equality and numeric values for order
comparisons. Unknown observations, a missing verified transport fault, or an
unsupported assertion produce an inconclusive verdict. Evidence includes
numeric observed values, response counters, machine-readable assertion results,
and listener reachability following the fault workload.

## Operating model

The worker supervises a global FIFO queue with up to 100 waiting jobs and one
active job across workers. Checkout matrices combine up to eight concurrency
levels and eight fault conditions, deduplicate axes, and pick up to 24 pairs in
seeded order. Batch admission is atomic and each selected workload has a
10-second deadline. `POST /explorations/preview` calculates the same plan without
admitting a job. `POST /explorations` with a project contract ID queues the batch.

The control plane supports local browser writes from its own origin and limits
JSON body size to 64 KiB. The AI adapter is optional and talks only to an
existing localhost model. It emits structured drafts and persists approved
definitions in one transaction. No experiment execution follows automatically.
The worker emits an OpenTelemetry-compatible `crashlab.run` span when an SDK
tracer provider is configured, with run ID, status and verdict attributes.
