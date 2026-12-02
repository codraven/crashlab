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
