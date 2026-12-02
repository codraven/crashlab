# CrashLab implementation progress

Baseline inspected on 2026-12-02 at `77d7a7f` on `develop`. Reviewed all
tracked files and 19 commits. The baseline included project persistence, a
schema validator, and scalar assertion evaluation.

- [x] 1. Engineering foundation. Backend dependency lock and test workflow.
- [x] 2. Control plane. Alembic migrations, project-scoped immutable
  experiments and contracts, durable run records, run listing and cancellation.
- [ ] 3. Durable worker and sandbox. PostgreSQL lease claims, expiry and
  cancellation state are implemented. A fresh in-memory checkout is the only
  eligible fixture. External resource lifecycle, cleanup and quarantine remain.
- [ ] 4. TCP and HTTP fault adapters. Implement and verify against isolated fixtures.
- [ ] 5. Business contract engine. Add typed observations, read-only evidence
  collection, detailed assertion results and recovery windows.
- [ ] 6. SafeChange, SyncLab and DependencyZero. Add supported workloads and
  evidence of observed fault effects.
- [ ] 7. Evidence and Failure Capsules. Add durable events, SSE, portable
  capsules, validated imports and isolated replay.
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
- Fault injection, benchmark detection, false positives, replay, browser tests,
  core coverage, cleanup and sample onboarding targets have no measurements.

## Resume

Read AGENTS.md and docs/IMPLEMENTATION.md. Run the backend suite from the
locked environment and point CRASHLAB_TEST_DATABASE_URL to a disposable
PostgreSQL database. The worker integration test drops its application tables
on teardown. Start with external sandbox resource ownership and cleanup
reconciliation before making network experiments available. Competitive
research remains unverified.
