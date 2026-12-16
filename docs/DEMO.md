# Competition submission and demonstration

## Submission description

**CrashLab — Crash your software before the real world does.**

CrashLab is a local resilience workbench that connects controlled failures to
business consequences. A developer can reproduce a breaking response change,
test retries and event ordering on a checkout, or check that a wallet transfer
conserves balances under repetition. The application shows which fault or
workload was observed, which invariant failed, and how to replay the result
from a portable Failure Capsule in the browser or CLI.

The current build uses a FastAPI control plane, an Angular workspace, a
PostgreSQL-backed async worker, and real loopback HTTP and Toxiproxy connections.
The bundled checkout and wallet fixtures include corrected and seeded
implementations. The repository's benchmark report records the exact cases and
scope. This is an isolated test workbench intended for local development and
regression checks.

## Prepare the demonstration

- Start the local stack and create a project named `Resilience demo`.
- Keep Experiment Studio open with a one-request checkout experiment named
  `Checkout contract drift`, configured with **Missing field**.
- Save an assertion that **Compatible responses** equals **1**.
- Run **Wallet double debit** once with the corrected implementation so its
  passed control is visible in Run History.
- Use a clean browser download directory for the capsule export and import.

## Three-minute video script

| Time | Screen | Narration |
| --- | --- | --- |
| 0:00–0:25 | Project Overview and topology | “Crash your software before the real world does. CrashLab lets you run controlled failures against an isolated fixture and see whether the business state still satisfies its contract.” |
| 0:25–0:55 | Experiment Studio and Contract Studio | “This checkout operation must return one compatible response. I’m going to remove the accepted field from the live response on our loopback proxy, then run the saved contract.” |
| 0:55–1:25 | Live timeline and evidence | “The worker executed the request, recorded that the mutation fired, and measured zero compatible responses. The fixture still responded afterward. The assertion shows exactly what the worker observed.” |
| 1:25–1:55 | Wallet corrected control and seeded double debit | “A healthy response alone can miss a business failure. The corrected wallet keeps the combined balance at 200. In the seeded variant, a repeated transfer debits the source twice, and the observed total falls to 190.” |
| 1:55–2:30 | Export capsule, import, queue replay | “This capsule carries the recipe and evidence. Importing it creates saved definitions. I can review them and replay in a clean fixture, or run the same regression through the CLI.” |
| 2:30–3:00 | Failure Explorer preview and benchmark report | “The explorer combines request concurrency with fault conditions within a fixed budget. The report shows exactly which seeded cases we detected and replayed, and which corrected controls passed.” |
