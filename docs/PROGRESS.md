# CrashLab implementation progress

Baseline inspected on 2026-12-02 at `77d7a7f` on `develop`. Reviewed all
tracked files and 19 commits. The baseline included project persistence, a
schema validator, and scalar assertion evaluation.

- [x] 1. Engineering foundation. Backend dependency lock and test workflow.
- [x] 2. Control plane. Alembic migrations, project-scoped immutable
  experiments and contracts, durable run records, run listing and cancellation.
- [ ] 3. Durable worker and sandbox. PostgreSQL lease claims, expiry and
  cancellation state are implemented. A fresh checkout runs on an ephemeral loopback listener. Cleanup is tested
  on success and task cancellation. External resource lifecycle and quarantine remain.
- [ ] 4. TCP and HTTP fault adapters. Verified local HTTP status, timeout, and
  response mutation faults. Toxiproxy and a separate programmable HTTP proxy remain.
- [ ] 5. Business contract engine. Add typed observations, read-only evidence
  collection, detailed assertion results and recovery windows.
- [ ] 6. SafeChange, SyncLab and DependencyZero. Add supported workloads and
  evidence of observed fault effects.
- [ ] 7. Evidence and Failure Capsules. Durable run transitions, SSE resume,
  assertion and fault counts, checkout JSON capsule and replay implemented.
  Per-request correlation, baseline comparisons and cross-fixture support remain.
- [ ] 8. Angular frontend. Build integrated dashboard, topology, studios,
  timeline, investigation and regression views.
- [ ] 9. Failure Explorer. Add bounded, seeded single and pairwise exploration.
- [ ] 10. AI, CLI and CI/CD. Backend CI is configured. Add run regression
  workflow, Typer commands and optional structured proposals with approval.
- [ ] 11. Demonstration apps and benchmarks. Build checkout and wallet service
  variants and measure faulty and corrected controls.
- [ ] 12. Security, performance and usability. Validate isolation, cleanup,
  resource controls, redaction, imports and browser workflows.
- [ ] 13. Release and competition material. Complete setup, reports, submission,
  demonstration and three-minute recording script.

## Test results

- Baseline backend suite: 13 passed.
- Foundation and worker suite with PostgreSQL 16: 16 passed, zero skipped.
  Exercised SQLite and PostgreSQL Alembic upgrade/check/downgrade, control-plane
  API, lease claim, queued and running cancellation state, and checkout
  verdicts. FastAPI emitted a TestClient/httpx deprecation warning.
- Expanded sandbox suite with PostgreSQL 16: 23 passed, zero skipped.
  Exercised real loopback HTTP timeouts, HTTP 503, missing fields, changed types,
  malformed JSON, and listener shutdown on normal completion and cancellation.
- Latest full backend suite: 23 passed with PostgreSQL 16, zero skipped.
  Also verified evidence persistence, SSE resume, checkout capsule round-trip
  and replay (one control), plus oversized and unauthorized capsule rejection.
- TCP fault injection, full cleanup suite, benchmark detection, false positives,
  replay rate, browser tests, core coverage, and onboarding targets remain unmeasured.

## Resume

Read AGENTS.md and docs/IMPLEMENTATION.md. Run the backend suite from the
locked environment and point CRASHLAB_TEST_DATABASE_URL to a disposable
PostgreSQL database. The worker integration test drops its application tables
on teardown. Start with external sandbox resource ownership and cleanup
reconciliation before making experiments against external services available. Competitive
research remains unverified.
