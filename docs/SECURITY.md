# Security validation

## Execution boundary

Run CrashLab on a trusted single-user machine or on a dedicated test runner.
The Compose web and API bindings use loopback. The worker creates ephemeral
loopback listeners and addresses only fixed checkout or wallet endpoints.
The optional TCP controller shares the worker's network namespace and binds
its control address to loopback. Keep it dedicated to CrashLab.

Experiment requests can select fixture names and bounded configuration. They
cannot provide a URL, shell command, local file or SQL statement. HTTPX disables
proxy environment variables and redirect following for workload, proxy and
local model traffic. The web API has no Docker socket. Business verification
reads bounded JSON observations over fixed GET routes. The PostgreSQL connection
stores control-plane metadata and does not connect to application databases.

## Verified controls

| Area | Evidence |
| --- | --- |
| Target scope | API and import tests reject unsupported targets and options. Real HTTP and TCP tests use worker-owned loopback listeners. |
| Resource limits | Tests cover concurrency above 20, a 64 KiB API write cap, and a 16 KiB capsule cap. The queue admits at most 100 pending jobs and the explorer at most 24 scenarios per request. |
| Browser write protection | Tests confirm cross-origin writes are denied and same-origin JSON requests work. |
| Cleanup | Tests check listener closure on success, application failure and cancellation. The TCP test verifies proxy removal. PostgreSQL lease tests fence expired writers. |
| Replay and imports | Capsules validate one versioned JSON document. Filesystem paths and archive extraction are outside the import format. Imported evidence cannot set a run verdict. |
| Evidence | Reports record aggregate counts, local numeric observations, fixed reasons and run IDs. Capsule labels are regenerated and raw HTTP bodies, headers and credentials are omitted. |
| AI | Schema tests reject injected target URLs. The local model is opt-in and approves no runs. Saving proposed definitions and queuing are separate operations. |

When TCP cleanup cannot be proved, the worker records an error and inconclusive
verdict. Later TCP runs cannot program a new toxic until the dedicated adapter
has verified that the reserved proxy is gone. That reconciliation also runs
after an expired worker lease. This protects the dedicated fixture namespace.
External sandbox lifecycle and organization-wide quarantine are future work.

## Limits of this validation

The current control plane assumes a trusted local operator. Multi-user
authentication and deployment against customer-supplied services have not been
validated. The filesystem and network policy of any isolated runner remain the
operator's responsibility. A successful post-fault GET verifies reachability at
that point. Application recovery across a configurable time window is future
work. The npm production dependency audit returned zero advisories at the time
of the scan. A full dependency, container and authorization audit remains open.
