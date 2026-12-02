# Benchmark methodology and results

Ran on December 2, 2026 against the host-run FastAPI API, PostgreSQL 16 queue,
asyncio worker, and Toxiproxy 2.12.0. The underlying checkout and wallet services
used clean per-run state and real loopback HTTP connections.

`backend/benchmarks/checkout.py` runs one corrected control, one seeded or
faulted run, and one replay for each case. A detection requires a failed
business assertion. A transport detection also requires the expected fault
observation. A replay must complete in a new fixture and produce identical
structured evidence. A control false positive is any corrected control that
does not report passed. The raw measurements are in
[BENCHMARK_RESULTS.json](BENCHMARK_RESULTS.json).

| Scope | Detected | Replayed | False positives |
| --- | ---: | ---: | ---: |
| Ten requested seeded defects, including breaking API shape | 10/10 | 10/10 | 0/10 |
| All measured cases, including additional response and network conditions | 15/15 | 15/15 | 0/15 |

There were 45 experiment executions across the expanded suite. The same protocol also passed against the Docker Compose stack on GitHub Actions. [CI run and report artifact](https://github.com/codraven/crashlab/actions/runs/46823074918) The six transport
conditions were missing field, changed type, malformed JSON, HTTP 503, timeout,
and TCP reset. The other nine cases exercise domain defects in the bundled
checkout and wallet implementations. Latency injection is supported and excluded
from this baseline, which evaluates failed assertions and fault observations.

This is one repeatable run of the defined fixture benchmark. Results apply to
the selected scenarios and version. They do not estimate real-world defects,
test arbitrary customer integrations, or guarantee schedule-deterministic
simulation.
