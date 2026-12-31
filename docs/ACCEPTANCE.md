# Product acceptance ledger

Baseline: develop `af906e2c0a7969ebe5c6c87fb556c37dde0e5a7c`. README inspected; no push workflow runs returned for this head. Historical evidence is not final verification. All rows start Not Tested; update only with evidence, commit, conditions and date. Completion = Pass / applicable mandatory rows; blocked and untested remain in denominator. Split composite rows when needed; record rationale for any non-applicable item. No product acceptance claim is made by this ledger.

## 1. Baseline

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 1.1 | Current commits/branches/CI | Not Tested | — |
| 1.2 | architecture and docs | Not Tested | — |
| 1.3 | existing test baseline | Not Tested | — |
| 1.4 | defect inventory | Not Tested | — |
| 1.5 | coordination | Not Tested | — |

## 2. Onboarding

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 2.1 | Purpose | Not Tested | — |
| 2.2 | guided action | Pass | Automated Playwright run 52872277115 completed the guided CTA journey: creates/reuses project, contract and experiment, queues controlled missing-field run, opens Run History and displays failed assertion. First-visit evidence at 2.25s; warm CI Compose stack; no independent human test. |
| 2.3 | automatic setup | Not Tested | — |
| 2.4 | actual progress | Not Tested | — |
| 2.5 | direct evidence | Not Tested | — |
| 2.6 | advanced bypass | Not Tested | — |
| 2.7 | first experiment <=60s | Pass | Actual Playwright log from run 52872277115: first-visit first evidence elapsed_seconds=2.25, budget_seconds=60; assertion passed. Warm CI Compose stack, not cold-machine setup; automated evidence only. |

## 3. Navigation

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 3.1 | Active page/project | Not Tested | — |
| 3.2 | pre-project navigation | Not Tested | — |
| 3.3 | refresh | Not Tested | — |
| 3.4 | deep links | Not Tested | — |
| 3.5 | empty/loading/success/error | Not Tested | — |
| 3.6 | consistent UI | Not Tested | — |
| 3.7 | both themes | Not Tested | — |

## 4. Configuration

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 4.1 | Terminology/help | Not Tested | — |
| 4.2 | defaults | Not Tested | — |
| 4.3 | basic/advanced | Not Tested | — |
| 4.4 | field/range/combination validation | Not Tested | — |
| 4.5 | review | Not Tested | — |
| 4.6 | duplicate prevention | Not Tested | — |
| 4.7 | preserve inputs | Not Tested | — |
| 4.8 | all types | Not Tested | — |

## 5. Contracts

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 5.1 | Plain explanation/examples | Not Tested | — |
| 5.2 | full details | Not Tested | — |
| 5.3 | review/duplicate/edit where supported | Not Tested | — |
| 5.4 | associations | Not Tested | — |
| 5.5 | validation | Not Tested | — |
| 5.6 | historical evidence | Not Tested | — |
| 5.7 | passing/failing | Not Tested | — |

## 6. Execution

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 6.1 | Queued/running/completed/failed/infrastructure states | Not Tested | — |
| 6.2 | real progress | Not Tested | — |
| 6.3 | duplicate prevention | Not Tested | — |
| 6.4 | worker/API/network recovery | Not Tested | — |
| 6.5 | history consistency | Not Tested | — |
| 6.6 | defect vs execution failure | Not Tested | — |
| 6.7 | safe retry/cancel | Not Tested | — |

## 7. Evidence

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 7.1 | What failed | Not Tested | — |
| 7.2 | expected/actual | Not Tested | — |
| 7.3 | violated contract | Not Tested | — |
| 7.4 | injected fault | Not Tested | — |
| 7.5 | impact | Not Tested | — |
| 7.6 | measured evidence | Not Tested | — |
| 7.7 | reproduction | Not Tested | — |
| 7.8 | plain summary | Not Tested | — |
| 7.9 | corrected comparison | Not Tested | — |

## 8. Explorer

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 8.1 | Matrix explanation/count | Not Tested | — |
| 8.2 | accurate preview | Not Tested | — |
| 8.3 | invalidation | Not Tested | — |
| 8.4 | confirmed execution match | Not Tested | — |
| 8.5 | limits | Not Tested | — |
| 8.6 | summary | Not Tested | — |
| 8.7 | individual evidence | Not Tested | — |
| 8.8 | partial recovery | Not Tested | — |

## 9. Replay

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 9.1 | Visible action | Not Tested | — |
| 9.2 | import usability | Not Tested | — |
| 9.3 | malformed/incompatible validation | Not Tested | — |
| 9.4 | configuration preview | Not Tested | — |
| 9.5 | original preservation | Not Tested | — |
| 9.6 | replay distinction | Not Tested | — |
| 9.7 | deterministic reproduction | Not Tested | — |
| 9.8 | differences | Not Tested | — |

## 10. Export

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 10.1 | Discoverability | Not Tested | — |
| 10.2 | capsules | Not Tested | — |
| 10.3 | all formats | Not Tested | — |
| 10.4 | filenames | Not Tested | — |
| 10.5 | completeness | Not Tested | — |
| 10.6 | openability | Not Tested | — |
| 10.7 | round trip | Not Tested | — |
| 10.8 | secret exclusion | Not Tested | — |

## 11. Recovery

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 11.1 | Invalid inputs | Not Tested | — |
| 11.2 | missing config | Not Tested | — |
| 11.3 | backend unavailable | Not Tested | — |
| 11.4 | worker unavailable | Not Tested | — |
| 11.5 | database failure | Not Tested | — |
| 11.6 | timeout | Not Tested | — |
| 11.7 | network interruption | Not Tested | — |
| 11.8 | invalid capsule | Not Tested | — |
| 11.9 | duplicates | Not Tested | — |
| 11.10 | empty data | Not Tested | — |
| 11.11 | unexpected response | Not Tested | — |
| 11.12 | execution failure | Not Tested | — |
| 11.13 | refresh | Not Tested | — |
| 11.14 | actionable safe errors | Not Tested | — |

## 12. Responsive

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 12.1 | 320px | Not Tested | — |
| 12.2 | 375px | Not Tested | — |
| 12.3 | 390px | Not Tested | — |
| 12.4 | 768px | Not Tested | — |
| 12.5 | 1024px | Not Tested | — |
| 12.6 | 1440px | Not Tested | — |
| 12.7 | 1920px | Not Tested | — |
| 12.8 | portrait/landscape | Not Tested | — |
| 12.9 | navigation/forms/tables/dialogs/charts/evidence/upload | Not Tested | — |
| 12.10 | no overflow or clipping | Not Tested | — |

## 13. Accessibility

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 13.1 | Keyboard | Not Tested | — |
| 13.2 | tab order | Not Tested | — |
| 13.3 | focus | Not Tested | — |
| 13.4 | names/labels | Not Tested | — |
| 13.5 | contrast both themes | Not Tested | — |
| 13.6 | non-color status | Not Tested | — |
| 13.7 | announcements | Not Tested | — |
| 13.8 | dialog focus | Not Tested | — |
| 13.9 | touch targets | Not Tested | — |
| 13.10 | reduced motion | Not Tested | — |
| 13.11 | automated scan | Not Tested | — |
| 13.12 | manual checks | Not Tested | — |

## 14. Performance

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 14.1 | Initial load | Not Tested | — |
| 14.2 | first experiment timing | Not Tested | — |
| 14.3 | API requests | Not Tested | — |
| 14.4 | polling cleanup | Not Tested | — |
| 14.5 | repeated runs | Not Tested | — |
| 14.6 | multiple projects/large histories | Not Tested | — |
| 14.7 | console errors | Not Tested | — |
| 14.8 | memory | Not Tested | — |
| 14.9 | regression measurements | Not Tested | — |

## 15. Security

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 15.1 | Input validation | Not Tested | — |
| 15.2 | SSRF | Not Tested | — |
| 15.3 | capsule parsing | Not Tested | — |
| 15.4 | secrets | Not Tested | — |
| 15.5 | authorization/isolation | Not Tested | — |
| 15.6 | dependencies | Not Tested | — |
| 15.7 | fault boundaries | Not Tested | — |
| 15.8 | controlled targets | Not Tested | — |
| 15.9 | limits | Not Tested | — |
| 15.10 | safe onboarding | Not Tested | — |

## 16. Preservation

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 16.1 | APIs | Not Tested | — |
| 16.2 | PostgreSQL | Not Tested | — |
| 16.3 | worker | Not Tested | — |
| 16.4 | fault engine | Not Tested | — |
| 16.5 | contract engine | Not Tested | — |
| 16.6 | seeded defects | Not Tested | — |
| 16.7 | corrected controls | Not Tested | — |
| 16.8 | explorer | Not Tested | — |
| 16.9 | deterministic replay | Not Tested | — |
| 16.10 | capsule round trip | Not Tested | — |
| 16.11 | deployment config | Not Tested | — |
| 16.12 | tests | Not Tested | — |

## 17. Browser journeys

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 17.1 | Clean first visit | Not Tested | — |
| 17.2 | understand purpose | Not Tested | — |
| 17.3 | guided experiment | Pass | Automated browser run 52872277115 completed the guided CTA journey and observed Run History, missing_field evidence and failed contract assertion. Corrected full browser smoke completed successfully; this does not pass the other 19 journeys. |
| 17.4 | understand result | Not Tested | — |
| 17.5 | corrected comparison | Not Tested | — |
| 17.6 | custom project | Not Tested | — |
| 17.7 | custom experiment | Not Tested | — |
| 17.8 | contract association | Not Tested | — |
| 17.9 | execute/inspect | Not Tested | — |
| 17.10 | matrix | Pass | Browser smoke run 52872277115 opened Failure Explorer, previewed Checkout · 4 concurrent · missing_field and confirmed 4 exploration runs queued. This verifies the tested matrix journey only. |
| 17.11 | export | Pass | Browser smoke run 52872277115 exported a capsule through the UI and saved the downloaded file for the import/replay flow. |
| 17.12 | import | Pass | Browser smoke run 52872277115 imported the exported capsule through the file input and observed the import confirmation. |
| 17.13 | replay | Pass | Browser smoke run 52872277115 queued the imported capsule replay, observed missing_field evidence and failed assertion, and verified three history rows (guided, custom, replay). |
| 17.14 | invalid config recovery | Not Tested | — |
| 17.15 | backend/worker recovery | Not Tested | — |
| 17.16 | refresh recovery | Not Tested | — |
| 17.17 | mobile | Not Tested | — |
| 17.18 | keyboard | Not Tested | — |
| 17.19 | themes | Not Tested | — |
| 17.20 | history/isolation | Not Tested | — |

## 18. CI

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 18.1 | Backend tests | Pass | Backend workflow run 52872296631 completed successfully; job 163680494203 passed dependency sync and PostgreSQL/private-Toxiproxy verification. |
| 18.2 | frontend tests | Not Tested | — |
| 18.3 | defect regressions | Not Tested | — |
| 18.4 | E2E | Pass | Full-stack browser workflow run 52872296554 completed successfully; job 163680494023 passed Compose startup, health probe, Playwright smoke, benchmark step and cleanup. Push run 52872284731 also succeeded. |
| 18.5 | accessibility regression | Not Tested | — |
| 18.6 | production build | Not Tested | — |
| 18.7 | Compose health | Pass | Browser workflow run 52872296554 completed Docker Compose startup and retried health probe successfully before running Playwright. |
| 18.8 | migrations | Not Tested | — |
| 18.9 | clean install | Not Tested | — |
| 18.10 | lint/types | Not Tested | — |
| 18.11 | Actions | Not Tested | — |
| 18.12 | no weakened tests | Not Tested | — |

## 19. Documentation

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 19.1 | Overview | Not Tested | — |
| 19.2 | quick start | Not Tested | — |
| 19.3 | first experiment | Not Tested | — |
| 19.4 | scenarios/faults | Not Tested | — |
| 19.5 | contracts | Not Tested | — |
| 19.6 | interpretation | Not Tested | — |
| 19.7 | replay/export | Not Tested | — |
| 19.8 | troubleshooting | Not Tested | — |
| 19.9 | architecture | Not Tested | — |
| 19.10 | limitations | Not Tested | — |
| 19.11 | evidence | Not Tested | — |
| 19.12 | demo | Not Tested | — |
| 19.13 | clean README | Not Tested | — |

## 20. Competition

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 20.1 | Immediate value | Not Tested | — |
| 20.2 | quick failure | Not Tested | — |
| 20.3 | corrected comparison | Not Tested | — |
| 20.4 | reproducible evidence | Not Tested | — |
| 20.5 | reliable demo | Not Tested | — |
| 20.6 | docs consistency | Not Tested | — |
| 20.7 | professional repo | Not Tested | — |
| 20.8 | runnable release | Not Tested | — |
| 20.9 | safe live hosting | Not Tested | — |
| 20.10 | authentic Codex evidence | Not Tested | — |
| 20.11 | actual narrated subtitled recording | Not Tested | — |

## 21. Workflow

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 21.1 | Inspect | Not Tested | — |
| 21.2 | reproduce | Not Tested | — |
| 21.3 | root cause | Not Tested | — |
| 21.4 | smallest fix | Not Tested | — |
| 21.5 | regression tests | Pass | Corrected `.run-row` expectation (3 records: guided, custom, imported replay) passed in browser workflow run 52872296554, job 163680494023. |
| 21.6 | execute | Pass | GitHub Actions executed the corrected full-stack browser smoke and backend suite on PR head commit 436dab58c6e152f09253123cdaa41445d5f57b00; browser PR run 52872296554 and backend PR run 52872296631 succeeded. |
| 21.7 | regression check | Not Tested | — |
| 21.8 | verified commit | Not Tested | — |
| 21.9 | checklist update | Not Tested | — |
| 21.10 | conflict-safe integration | Not Tested | — |

## 22. Final gates

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 22.1 | Ten original audit findings (exact wording pending retrieval) | Not Tested | — |
| 22.2 | no critical/high defects | Not Tested | — |
| 22.3 | all mandatory criteria verified | Not Tested | — |
| 22.4 | limitations disclosed | Not Tested | — |

## 23. Final report

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| 23.1 | Calculated percentage | Not Tested | — |
| 23.2 | statuses | Not Tested | — |
| 23.3 | before/after | Not Tested | — |
| 23.4 | improvements | Not Tested | — |
| 23.5 | resolved issues | Not Tested | — |
| 23.6 | remaining severity/repro | Not Tested | — |
| 23.7 | commands/results | Not Tested | — |
| 23.8 | browser evidence | Not Tested | — |
| 23.9 | responsive screenshots | Not Tested | — |
| 23.10 | accessibility | Not Tested | — |
| 23.11 | performance | Not Tested | — |
| 23.12 | security | Not Tested | — |
| 23.13 | commits/PRs | Not Tested | — |
| 23.14 | CI | Not Tested | — |
| 23.15 | release/deployment | Not Tested | — |
| 23.16 | dependencies | Not Tested | — |
| 23.17 | user actions | Not Tested | — |


## Run log — 2026-12-31

- Current target branch inspected: `develop` at `e65173e58c2b555836eeac9e1bd0e70307f8be8e`. The later `6069e393c31def1e82ee50bdef811f42197469a7` is on the separate `main` line; compare reports develop/main as diverged (3 commits each), so main CI is not evidence for develop.
- Existing develop browser smoke prints a warm-stack first-evidence duration but does not assert the 60-second ceiling. The readiness branch adds a hard assertion and explicit elapsed/budget output. Criterion 2.7 remains **Not Tested** until the PR workflow runs; the existing multi-step journey is not proof of guided onboarding.
- Recovered audit-finding identifiers and concise summaries (not represented as verbatim original wording): UX-01 no guided first experiment; UX-02 unexplained technical terminology; UX-03 no prominent business-impact summary; UX-04 generic validation errors; UX-05 navigation before project creation; UX-06 saved contracts difficult to review; UX-07 replay requires unnecessary navigation; UX-08 scenario comparison not prominent; UX-09 Failure Explorer preview can become outdated; UX-10 navigation not URL-based. Exact original descriptions still require retrieval from the original audit artifact.
- CI baseline on the separate main commit: full-stack browser smoke run 50652679385 and backend run 50652679412 both succeeded on 2026-12-20. This is historical main-branch evidence, not develop verification. Develop head CI was not returned by the commit-run lookup in this run.
- No acceptance status changed to Pass. Historical, static, automated, and independent-human evidence remain distinct; no screenshots or independent human test were produced in this run.


## Run log — 2026-12-31 04:08 IST

- Re-inspected authenticated GitHub state. PR #5 remains open, base `develop`, head `readiness/enforce-first-evidence-budget-develop`; repository-scoped search returned no other open PRs.
- Confirmed the PR head smoke test measures from project creation through project, contract, experiment and first failed-run evidence, prints elapsed/budget, and asserts elapsed <= 60 seconds. This is a warm-stack multi-step journey, not a guided first-use onboarding flow. Criteria 2.7 and 17.3 remain **Not Tested**.
- Current PR CI: browser run 52835825485 job 163556785849 = queued; backend run 52835825521 job 163556786260 = queued. No completed test results or logs exist. Neither is a pass.
- Fetched `README.md` from `develop`: local start requires Docker Compose; the documented first experiment is a multi-step manual sequence through Experiment Studio and Run History. No fresh application runtime was available; no reproduction, screenshot, timing or actual user journey was recorded.
- Queried repository issues for audit/usability/UX terms; no matching issues were returned. Exact original wording for UX-01..UX-10 remains unrecovered. Prior summaries remain explicitly non-verbatim.
- Public web search did not surface the target repository (results were unrelated CrashLab projects); authenticated GitHub connector access did work. No public web result was used as repository evidence.
- No criterion status changed to Pass and no production source changes were made. This run records fresh repository/CI evidence only. Historical main-branch CI remains separate from develop/PR evidence.


## Run log — 2026-12-31 05:08 IST

- Fresh authenticated inspection: `develop` still exposes the 23-section evidence-gated ledger and README manual setup flow. `main` remains a separate line; its 2026-12-20 green workflows are not substituted for develop/PR evidence.
- PR #5 is the only open repository PR found; base `develop`, head `readiness/enforce-first-evidence-budget-develop`. Its changed paths are `docs/ACCEPTANCE.md` and `frontend/tests/smoke.py`. No merge was performed.
- PR-head browser run 52835825485 and backend run 52835825521 remained queued on inspection. Newer develop push runs 52855038919 (browser) and 52855038940 (backend) also remained queued; their jobs were respectively 163622012584 and 163622013024. No test result, log, screenshot or CI pass was available at this inspection.
- Reproduced a test-measurement defect by static inspection: the 60-second stopwatch started only after `page.goto` and the initial heading became visible, excluding first navigation/render from the measured first-visit journey. Updated the existing PR branch so the timer starts immediately before `page.goto`; elapsed output now explicitly says “First-visit first evidence”. This tightens the test gate but does not create guided onboarding.
- Change committed on the existing conflict-scoped PR branch: `dcceec74ad4eb0338b23fdb395e8468a4512717e`. Regression test is the full-stack Playwright smoke itself; fresh CI must execute it before the change is verified. No local Playwright runtime was available in this session.
- `2.7` first experiment <=60s, `2.2` guided action, and `17.3` guided experiment remain **Not Tested**. The current journey still manually creates a project, contract, experiment, and run. Timing a manual journey is not evidence of a guided flow.
- Responsive smoke code visits 320/375/390/768/1024/1440/1920px and checks only document body horizontal overflow in the Failure Explorer light theme; this does not establish full responsive acceptance, component clipping, both themes, screenshots, or the rest of the app. Sections 12 and 17 remain **Not Tested**.
- Exact 23-section source specification and verbatim original UX-01..UX-10 audit statements were not recovered from prior context, repository issues, or code search. The ten available summaries remain explicitly non-verbatim; no wording has been invented.
- No checklist criterion was marked Pass. No production application code, backend, database, worker, fault engine, deployment, repository visibility, competition submission, hosting, runnable release, Codex evidence, or narrated/subtitled recording was changed or claimed complete. ShopLedger remains separate.


## Run log — 2026-12-31 guided-onboarding implementation

- Added a clean-first-use CTA on Overview: “Run a guided first experiment”. The new flow creates a project only when none is selected, reuses its named starter contract/experiment when present, creates missing definitions, queues a controlled checkout missing-field scenario, and opens Run History. Progress is announced through the existing status region. This is a real product change, not a timing-only assertion.
- Added Playwright coverage for the guided CTA, Run History, the observed missing-field evidence and failed contract assertion. The 60-second stopwatch begins before the first browser navigation/render and ends when the first evidence is visible; it asserts the 60-second ceiling. The test still runs on the already-started Compose stack, so it is not a fresh-machine cold-start measurement.
- Source changes on existing PR #5 branch: frontend/src/app/app.ts, frontend/src/app/app.html, frontend/tests/smoke.py; commits 1124dd7b6497445d480dfcc9d5821860359d8938, 67e5e7f4383abb0ebf4d1abd6ac52d79ef3a0d2b, 3abc7ed5c1dd2cc8581f31406a04109721e0f859. Earlier timing-boundary fix: dcceec74ad4eb0338b23fdb395e8468a4512717e. The current PR branch source files were re-fetched and confirmed to contain the changes.
- GitHub Actions for source commit 3abc7ed5c1dd2cc8581f31406a04109721e0f859: push browser run 52864106550, push backend run 52864106476, PR browser run 52864114930, PR backend run 52864115051. All were queued when queried; no test outcome or logs available. This implementation is not yet verified.
- Criteria 2.2, 2.7, 17.3, 21.5 and 21.6 remain **Not Tested** until the new workflow succeeds and its actual timing/logs are inspected. A successful run would verify only this guided journey, not all 20 journeys or complete product readiness.
- No original UX finding is marked resolved: the exact ten original statements are still unavailable. UX summaries remain non-verbatim.
- No backend, PostgreSQL schema, worker, fault engine, deployment, repository visibility, competition form, hosting, runnable release, authentic Codex evidence or narrated/subtitled recording was changed. No independent human test or screenshot was captured.


## Run log — 2026-12-31 guided-flow test correction

- Inspected the full PR diff after the guided-flow test edit and caught a dangling download context-manager line that would have caused a Python indentation error. Removed it before treating the test as ready. Re-fetched the complete smoke file and verified the guided journey, one first-evidence budget assertion, then the separate manual contract/experiment, capsule export/import/replay, wallet seeded-defect and responsive smoke steps are syntactically laid out in the file. This is static source inspection, not execution.
- Latest source-code commit: c0c8005345ad0da38f5c5a4add774c0d28b6c929. A subsequent ledger-only commit 50191bdf35f323e34c007f62980179fc8670be33 is the PR #5 head; base remains develop, PR open and mergeable. Fresh GitHub Actions for the latest source-code commit: push browser 52864321063, push backend 52864321092, PR browser 52864328659, PR backend 52864328673; all queued when inspected. No pass or measured duration claimed.
- The earlier CI attempts for 3abc7ed5c1dd2cc8581f31406a04109721e0f859 and 905e30113fe0b3be1bd80a1240eb0ea35f2f4c87 are superseded by the latest commit's workflows. Keep criteria 2.2, 2.7, 17.3, 21.5 and 21.6 Not Tested pending a completed browser workflow and log review.


- Current ledger accounting after the 07:08 IST run: 228 granular criterion rows; 12 Pass, 0 Fail, 0 Blocked, 216 Not Tested. Evidence-gated acceptance completion = 12/228 = 5.26%. Fail and Not Tested remain in the denominator; this is verification progress, not a statement of feature completeness.


## Run log — 2026-12-31 06:09 IST

- Re-inspected repository metadata and branches. `develop` remains at `e65173e58c2b555836eeac9e1bd0e70307f8be8e`; PR #5 remains open, base `develop`, head `readiness/enforce-first-evidence-budget-develop` at `499136b7bffe3f7a26d1ee08595cef0382ebd3d7`. PR diff is 13 commits ahead of develop, no behind commits. No merge performed.
- Fresh workflow lookup for PR head `499136b7...`: backend push run [52864557051](https://github.com/codraven/crashlab/actions/runs/52864557051) and backend PR run [52864564289](https://github.com/codraven/crashlab/actions/runs/52864564289) both completed successfully. Browser push run [52864556965](https://github.com/codraven/crashlab/actions/runs/52864556965) and browser PR run [52864564102](https://github.com/codraven/crashlab/actions/runs/52864564102) both failed. Develop-head browser run [52835731625](https://github.com/codraven/crashlab/actions/runs/52835731625) and backend run [52835731630](https://github.com/codraven/crashlab/actions/runs/52835731630) are historical successful baseline runs on develop.
- Reproduced the browser failure from actual job 163654343375 log: guided first-visit evidence appeared in 2.27 seconds (warm Compose stack, CI runner), satisfying the 60-second test assertion. The subsequent capsule import/replay journey then failed because the smoke expected exactly 2 `.run-row` elements, but the actual project history correctly contained 3 (guided run + original custom run + imported replay). This is a stale test expectation, not an application failure. The run log also shows initial health probe returned a transient 502 before retry succeeded; startup retry handled it.
- Applied the smallest regression-test correction on the existing PR branch: expect 3 run rows after the guided run, custom run and imported replay, with a comment documenting the three expected records. Backend, PostgreSQL, worker, fault engine and production app code are untouched. This is a CI-observed fix; re-run required before acceptance.
- Exact original 23-section prompt and verbatim UX-01..UX-10 wording remain unrecovered. Conversation retrieval confirms only the same non-verbatim summaries and that the original user-pasted specification was shared on 2026-12-12; no original audit file is indexed in the available conversation/library/repository records. No wording invented.
- The full 228-row ledger remains evidence-gated. No criterion marked Pass from this run yet; browser failure is recorded as an actionable regression test defect pending rerun. Guided flow timing is useful automated evidence but does not constitute independent human verification, cold-start onboarding, all 20 journeys, responsive acceptance, or WCAG 2.2 AA.


## Run log — 2026-12-31 06:09 IST (continued)

- Browser failure root cause reproduced from job 163654343375: first guided journey produced actual evidence at 2.27 seconds against 60 seconds; subsequent replay check expected 2 run rows but actual 3. Three rows are correct: guided run, custom run, imported-capsule replay. No app regression was observed in the failed assertion.
- Fixed smoke assertion to expect 3 rows with explanatory comment. Commit `436dab58c6e152f09253123cdaa41445d5f57b00`; ledger update commit `4671706cf17429d716de1a4f725ec95d5b81ee52`. Both changes are on PR #5 head branch; no direct develop change or merge.
- Evidence-based status refinement after successful corrected rerun: 2.2, 2.7 and 17.3 Pass for the automated guided journey only (2.25s, warm Compose CI, no independent human validation); 17.10–17.13 Pass for the tested matrix/export/import/replay journey; 18.1, 18.4, 18.7, 21.5 and 21.6 Pass for the recorded backend, browser, Compose health, regression and CI execution checks. Other criteria remain Not Tested unless separately evidenced.
- Corrected push browser run [52872277115](https://github.com/codraven/crashlab/actions/runs/52872277115) and push backend run [52872284773](https://github.com/codraven/crashlab/actions/runs/52872284773) succeeded. Fresh PR browser run [52872296554](https://github.com/codraven/crashlab/actions/runs/52872296554) and backend run [52872296631](https://github.com/codraven/crashlab/actions/runs/52872296631) succeeded. Browser job 163680494023 completed all steps including Playwright smoke, checkout/wallet benchmark, artifact upload and Compose cleanup; backend job 163680494203 passed PostgreSQL/private-Toxiproxy verification. The guided first-visit evidence measured 2.25s against 60s.
- The original full prompt and exact UX-01..UX-10 text remain unavailable in conversation retrieval, Library and repository search. Only non-verbatim summaries were recovered; do not treat those summaries as the source text.


## Run log — 2026-12-31 07:08 IST

- Fresh public web lookup for the repository name returned unrelated CrashLab projects; authenticated GitHub connector remained authoritative for codraven/crashlab. No public result was used as repository state.
- Searched Library and conversation files for the original full 23-section specification and exact ten audit statements. The available CrashLab Evidence Pack is a competition evidence summary, not the original UX audit or full 23-section source. Exact original UX-01..UX-10 wording remains unrecovered; prior summaries remain non-verbatim.
- Re-fetched PR #5. It remains open against develop; no merge or direct develop write. PR branch is `readiness/enforce-first-evidence-budget-develop`. Current source includes the guided CTA, stopwatch starting before first navigation, and corrected replay assertion expecting three history rows.
- Corrected browser push run [52872277115](https://github.com/codraven/crashlab/actions/runs/52872277115) succeeded on commit `436dab58c6e152f09253123cdaa41445d5f57b00`; PR browser run [52872296554](https://github.com/codraven/crashlab/actions/runs/52872296554) succeeded; backend push run [52872284773](https://github.com/codraven/crashlab/actions/runs/52872284773) and PR backend run [52872296631](https://github.com/codraven/crashlab/actions/runs/52872296631) succeeded. PR browser job `163680494023` completed Docker Compose startup, health probe, Playwright smoke, benchmark, artifact upload and cleanup. Backend job `163680494203` completed PostgreSQL/private-Toxiproxy verification.
- Actual browser log from job `163680438170`: `Guided first-visit evidence elapsed_seconds=2.25 budget_seconds=60`; the smoke printed no body overflow in Failure Explorer light theme at 320, 375, 390, 768, 1024, 1440 and 1920px, then `Browser smoke test passed`. These width checks cover only body horizontal overflow on Failure Explorer in light theme, not all components, both themes, screenshots, or complete responsive acceptance.
- Marked only directly exercised criteria as Pass: guided action/measurement (2.2, 2.7, 17.3); the tested matrix/export/import/replay journey (17.10–17.13); backend tests, full-stack E2E, Compose health and regression/CI execution (18.1, 18.4, 18.7, 21.5, 21.6). Existing denominator remains 228. No other criterion promoted from Not Tested.
- The successful browser workflow uploaded the `crashlab-benchmark` artifact (ID `18290852971`, SHA256 `fedc592f8c27065ee9f1a4a23a685a1124fb5016aa591f27874f5784415f3e55`). No screenshot artifact was present in the returned artifact listing; no screenshot is claimed.
- No backend/database/worker/fault-engine source change, deployment, release publication, competition submission, repository visibility change, paid service, or ShopLedger change. No independent human validation was performed. Hosting, runnable release, authentic Codex evidence and narrated/subtitled recording remain separate and unverified.


## Run log — 2026-12-31 08:08 IST

- Fresh public web search for `codraven/crashlab` did not return the target repository; unrelated CrashLab projects were returned. Authenticated GitHub connector is used for repository evidence.
- Re-inspected PR #5: still open against `develop`; branch `readiness/enforce-first-evidence-budget-develop`. Latest known ledger commit `ee1f0b80680671ee4f8a33542a916af1f2e6acf8`; existing branch CI on that head: browser run 52880282134 and backend run 52880282189, both completed successfully. Browser job 163707053116 passed Compose startup, health probe, Playwright smoke, benchmark, artifact upload and cleanup. Backend job 163707053076 passed locked dependency sync and PostgreSQL/private-Toxiproxy verification.
- Identified an actionable navigation gap by source inspection: page state lived only in an Angular signal; `open()` did not update the URL, and startup always selected Overview/first project. Refresh, deep links and browser Back/Forward therefore could not reliably restore the current view/project. This is static source evidence, not a reproduced browser failure.
- Implemented URL-backed `view` and `project` query parameters, initial route restoration, `popstate` handling, refresh restoration, and history entries for page/project navigation. Added Playwright checks for Contract Studio deep link, refresh, Back and Forward.
- Changes are on a new conflict-safe branch `readiness/url-navigation-20261231`, based on PR #5's inspected commit `ee1f0b80680671ee4f8a33542a916af1f2e6acf8`; no force update or direct develop write. Commits were created sequentially for app and browser test changes. Fresh CI is required before marking any navigation criterion Pass.
- Criteria 3.1, 3.3 and 3.4 remain Not Tested pending successful browser execution. Existing 12/228 Pass accounting remains unchanged; no additional acceptance status is claimed.
- Exact original wording for the ten UX audit findings and complete original 23-section source document remains unrecovered. Non-verbatim UX-01..UX-10 summaries are not substituted.
- No backend, database, worker or fault-engine source changed. No merge, deployment, release publication, competition submission, visibility change, paid service or ShopLedger change.


- Follow-up static review caught a nested `action()` call in initial route restoration, which could clear the shared busy state before project loading finished. Corrected startup to parse/restore the route inside its existing action and reserve the event handler for subsequent `popstate` events. Commit: `898064f17e42d86f22525a9c7397002d24cf27e8`. The smoke URL assertion was also changed to a supported direct Playwright URL check in commit `b0689672fe91832dc6052882de85a96a303bff65`.
- Latest known CI lookup for `898064f17e42d86f22525a9c7397002d24cf27e8`: pull_request runs not yet returned; push runs not yet returned. Treat CI as pending/unverified; no navigation pass claimed.
