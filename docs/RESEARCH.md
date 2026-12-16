# Product landscape

Reviewed official product documentation and original issue reports on December 2,
2026. These sources establish feature overlap and concrete requests. The issue
reports represent individual users.

| Product | Documented capability | Relevance to CrashLab |
| --- | --- | --- |
| Antithesis | Fault controls, correctness assertions, causality analysis, and multiverse debugging. | Preserve relevant test properties and evidence. CrashLab replays an isolated fixture recipe. [Product documentation](https://antithesis.com/docs/introduction/welcome/) |
| Gremlin | Scenarios combine health checks and experiments, with halt and recovery checks. | Keep service reachability and contract verdict visible as separate evidence. [Scenario documentation](https://www.gremlin.com/docs/fault-injection-scenarios) |
| Steadybit | Agents discover hosts, containers, and applications for a central experimentation platform. | Expose target topology and execution scope. [Product documentation](https://docs.steadybit.com/) |
| Chaos Mesh | Kubernetes supports disconnections, delays, reordering, loss, and bandwidth limits through NetworkChaos. | Put network conditions behind scoped, reversible adapters. [NetworkChaos documentation](https://chaos-mesh.org/docs/simulate-network-chaos-on-kubernetes/) |
| Toxiproxy | Programmable TCP proxies and toxics. | Reuse its actual TCP reset mechanism in the dedicated fixture namespace. [Project documentation](https://github.com/Shopify/toxiproxy) |
| WireMock | HTTP response faults, delays, request matching, and stateful stubbing. | Use explicit response mutations and bounded HTTP faults for compatibility testing. [Fault documentation](https://wiremock.org/docs/simulating-faults/) |
| ERPChaos | Business transaction invariants, fault injection, replay, and a composite GitHub Action. | Treat business invariants and replay as established capabilities. Position CrashLab around the integrated local browser and regression workflow. [Project documentation](https://github.com/islamelsabahy/erpchaos) |

## Developer requests

- A contributor asked for a small Docker Compose example that demonstrates
  fixed toxics and lowers the setup cost for a first test. [Issue 647](https://github.com/Shopify/toxiproxy/issues/647)
- A team reported that managing many proxies and toxics through the CLI became
  complex and shared a UI they built for that workflow. [Issue 641](https://github.com/Shopify/toxiproxy/issues/641)
- A developer wanted to trigger a toxic after observing a particular message
  in transit. [Issue 518](https://github.com/Shopify/toxiproxy/issues/518)
- Another developer requested declarative toxic definitions to reduce the need
  for startup wiring. [Issue 447](https://github.com/Shopify/toxiproxy/issues/447)
- A user asked to see which toxic affected an individual request when several
  are active. [Issue 414](https://github.com/Shopify/toxiproxy/issues/414)

CrashLab responds to the setup and workflow requests with a local stack,
saved definitions, a visual run history, and portable capsules. Its current
evidence records observed fault counts and assertion values. Per-request toxic
attribution and message-triggered multi-fault conditions remain outside the
implemented scope.
