# CrashLab

**Crash your software before the real world does.**

CrashLab is a local-first resilience lab for API compatibility, checkout and
wallet correctness, and dependency faults. Run an experiment against an isolated
fixture, inspect the observed failure and the contract verdict, and save a Failure
Capsule to replay it in another project or in CI.

## Start locally

Requirements are Docker with Compose and a private workstation or sandbox.
Run from the repository root.

```sh
export CRASHLAB_POSTGRES_PASSWORD="$(openssl rand -hex 24)"
docker compose up --build -d
```

Open **http://127.0.0.1:4200**. The API docs are at
**http://127.0.0.1:8090/docs**. Only loopback host ports are published. The worker
provides fresh fixture state and a dedicated Toxiproxy sidecar. Use the same
database password on subsequent starts with the existing named volume.
`docker compose down` stops the stack and retains its projects and evidence.

For a host-run stack, use the [backend development guide](backend/README.md) and
the [frontend development guide](frontend/README.md). See the [deployment
verification status](docs/PROGRESS.md) for current Cloud testing constraints.

## Run a checkout or wallet experiment

1. Create a project and open **Experiment Studio**.
2. Under **Business scenarios**, run **Wallet double debit** with the corrected
   implementation. Repeat with **Seeded defect**.
3. Compare the balance conservation assertion in **Run History**. Export the
   failed run's capsule, import it, and queue the selected replay.
4. To test compatibility, create a contract asserting **Compatible responses**
   equals **1**. Save a one-request checkout experiment with **Missing field**,
   then queue it with that contract.

The [demo guide](docs/DEMO.md) includes the recording script. The [implementation
specification](docs/IMPLEMENTATION.md), [security validation](docs/SECURITY.md),
and [progress and results](docs/PROGRESS.md) describe the supported fixture scope
and remaining production work.

## Regression CLI

From `backend` with locked dependencies installed, use the IDs returned by the
API.

```sh
uv run --locked python -m app.cli run PROJECT_ID EXPERIMENT_ID CONTRACT_ID
uv run --locked python -m app.cli replay PROJECT_ID ./failure.json
```

Exit 0 means passed, exit 1 means failed, and exit 2 means inconclusive,
cancelled, or an operational error. Both commands target a local API.
