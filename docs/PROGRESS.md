# CrashLab implementation progress

Baseline inspected on December 2, 2026 at `77d7a7f` on private
`codraven/crashlab` branch `develop`. Reviewed the tracked tree, 19 commits,
AGENTS.md and the implementation baseline. Baseline suite passed all 13 tests.

## Milestones

- [x] 1. Engineering foundation. Added backend and frontend locks, repository
  documentation, development setup and test workflows.
- [x] 2. Control plane. Added PostgreSQL models, versioned Alembic migrations,
  project-scoped definitions, durable run records, listing and cancellation.
- [ ] 3. Durable worker and sandbox. Verified fenced PostgreSQL claims and lease
  expiry, async cancellation, ephemeral loopback services, and Toxiproxy
  reconciliation. Operator-managed application sandboxes remain open.
- [x] 4. TCP and HTTP adapters. Real TCP reset, programmable loopback HTTP
  proxy, checked application reachability, and verified proxy removal for the
  built-in fixtures.
- [ ] 5. Business Contract Engine. Verified deterministic scalar rules on live
  fixture state, including uniqueness, consistency and conservation. External
  database readers and configurable recovery windows remain open.
- [x] 6. SafeChange, SyncLab and DependencyZero for bundled fixtures. Added
  response mutations, concurrency, duplicates, event ordering and dependency faults.
- [ ] 7. Evidence and Failure Capsules. Verified durable lifecycle, resumable SSE,
  aggregate fault and request evidence, assertion values and guarded capsule
  replay. Per-request event correlation and automatic baseline attribution remain.
- [x] 8. Angular workspace for the supported fixtures. Added project dashboard,
  topology, studios, live timeline, evidence, capsule replay, and run history.
- [x] 9. Failure Explorer. Verified seeded matrix preview and atomic bounded batch
  admission across concurrency and fault conditions.
- [ ] 10. AI, CLI and CI/CD. Verified Typer run and replay, configured CI workflows,
  and implemented opt-in localhost AI drafts with an approval step. Local-model
  schema tests used an emulated response. Live model verification remains open.
  Both GitHub Actions workflows passed on the tested source commit.
- [x] 11. Sample apps and benchmarks. Added checkout and wallet with corrected
  and seeded implementations. Executed the defined end-to-end benchmark.
- [ ] 12. Hardening. Verified request caps, cross-origin rejection, restricted
  targets, cleanup, lease fencing, and capsule validation. Multi-user access,
  external sandbox isolation, a full dependency audit and production load testing
  remain open.
- [x] 13. Documentation and competition materials for the current build. Added
  setup and deployment instructions, benchmark and security reports, competitor
  research, submission copy, demo guide and a three-minute video script.

## Verified results

| Check | Result |
| --- | --- |
| Final backend | 42 passed, zero skipped against PostgreSQL 16 and Toxiproxy 2.12.0. One Starlette TestClient/httpx deprecation warning. |
| Core coverage | 92% combined statement and branch coverage across business, exploration, sandbox, TCP, verification and worker modules. |
| PostgreSQL migrations | Upgrade, metadata check and downgrade passed, with SQLite coverage for the control plane. |
| Detection and replay | All 10 requested seeded defects detected and replayed. Expanded benchmark detected 15/15, replayed 15/15 and reported zero failures across 15 corrected controls. |
| Cleanup | All implemented tests passed, including listener close after success, failure and cancellation, TCP proxy removal, failed cleanup gate and expired lease fencing. |
| Browser and build | Angular production build succeeded. Chromium smoke passed through the real API and PostgreSQL worker, including mutation evidence, capsule replay, wallet fault, exploration, theme switch and mobile overflow. |
| Onboarding | 3.32 seconds from entering a project name to first evidence in the scripted Chromium flow on an already-running stack. GitHub Actions built and started the stack in 45 seconds and completed the full browser smoke in 7 seconds. These describe the CI runner, with no measurement of a fresh workstation. |
| CLI | Verified run exit 0 for a control, run exit 1 for a failure, and replay exit 1 for the same failure. |
| npm production audit | Zero advisories reported on the committed dependency lock. Development packages and container images are outside this measurement. |
| Compose | GitHub Actions built and started the whole Compose stack, passed Chromium smoke and the 15-case end-to-end benchmark, uploaded the report and shut down the stack. Cloud local Docker ran out of build storage. The host-run stack provided independent end-to-end verification. |

GitHub Actions verified source commit `f88372c`. [Backend tests](https://github.com/codraven/crashlab/actions/runs/46823074852) · [Compose, Chromium and benchmark](https://github.com/codraven/crashlab/actions/runs/46823074918)

The full benchmark protocol and raw results are in [BENCHMARK.md](BENCHMARK.md).
See [SECURITY.md](SECURITY.md) for scope and findings.

## Resume

1. Start on `develop`. Use the verified Compose workflow for a release
   smoke test. Measure cold-start onboarding on the intended workstation.
2. Use a disposable PostgreSQL database and the dedicated loopback Toxiproxy
   controller for the backend integration command in `.github/workflows/backend.yml`.
   Its tests downgrade their database schema.
3. Keep external target onboarding gated on operator-owned environment
   registration, per-run resource ownership and reconciliation. Add
   read-only observation adapters, recovery windows and authorization before
   widening the execution boundary.
4. Verify the optional AI flow with an installed local model and review the
   open evidence and production-hardening items above.
