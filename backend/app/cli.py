"""CrashLab regression commands for a private local control plane."""

import json
import time
from pathlib import Path
from typing import Annotated
from uuid import UUID

import httpx
import typer

cli = typer.Typer(no_args_is_help=True)
Api = Annotated[str, typer.Option(envvar="CRASHLAB_API_URL")]


def local_client(api: str) -> httpx.Client:
    try:
        url = httpx.URL(api)
    except httpx.InvalidURL:
        raise typer.BadParameter("Enter a local CrashLab API origin") from None
    if (
        url.scheme not in {"http", "https"}
        or url.host not in {"127.0.0.1", "::1", "localhost"}
        or url.userinfo
        or url.query
        or url.fragment
        or url.path != "/"
    ):
        raise typer.BadParameter("Enter a local CrashLab API origin")
    return httpx.Client(
        base_url=url, timeout=5, trust_env=False, follow_redirects=False
    )


def request(client: httpx.Client, method: str, path: str, **kwargs) -> dict:
    try:
        response = client.request(method, path, **kwargs)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as error:
        typer.echo(
            f"CrashLab request failed with HTTP {error.response.status_code}", err=True
        )
    except (httpx.HTTPError, ValueError):
        typer.echo("Could not read a response from the CrashLab API", err=True)
    raise typer.Exit(2)


def wait_for_run(client: httpx.Client, project: str, run: dict, timeout: int) -> None:
    deadline = time.monotonic() + timeout
    while run["status"] in {"queued", "running"}:
        if time.monotonic() >= deadline:
            typer.echo(json.dumps(run, indent=2))
            typer.echo(
                "Wait exceeded its deadline. The run remains in the queue or worker.",
                err=True,
            )
            raise typer.Exit(2)
        time.sleep(0.5)
        run = request(client, "GET", f"{project}/runs/{run['id']}")
    typer.echo(json.dumps(run, indent=2))
    if run["status"] != "completed" or run["verdict"] == "inconclusive":
        raise typer.Exit(2)
    if run["verdict"] == "failed":
        raise typer.Exit(1)


def queue(
    client: httpx.Client,
    project: str,
    experiment_id: str,
    contract_id: str,
    timeout: int,
) -> None:
    run = request(
        client,
        "POST",
        f"{project}/experiments/{experiment_id}/runs",
        json={"contract_id": contract_id},
    )
    wait_for_run(client, project, run, timeout)


@cli.command()
def run(
    project_id: UUID,
    experiment_id: UUID,
    contract_id: UUID,
    api: Api = "http://127.0.0.1:8090",
    timeout: Annotated[int, typer.Option(min=1, max=600)] = 150,
) -> None:
    """Queue saved definitions and exit with the regression result."""
    with local_client(api) as client:
        queue(
            client,
            f"/api/v1/projects/{project_id}",
            str(experiment_id),
            str(contract_id),
            timeout,
        )


@cli.command()
def replay(
    project_id: UUID,
    capsule: Annotated[
        Path, typer.Argument(exists=True, dir_okay=False, readable=True)
    ],
    api: Api = "http://127.0.0.1:8090",
    timeout: Annotated[int, typer.Option(min=1, max=600)] = 150,
) -> None:
    """Import and run a portable checkout capsule."""
    with capsule.open("rb") as file:
        payload = file.read(16385)
    if len(payload) > 16384:
        raise typer.BadParameter("Capsule exceeds 16 KiB")
    project = f"/api/v1/projects/{project_id}"
    with local_client(api) as client:
        imported = request(
            client,
            "POST",
            f"{project}/capsules/import",
            content=payload,
            headers={"Content-Type": "application/json"},
        )
        queue(
            client, project, imported["experiment_id"], imported["contract_id"], timeout
        )


if __name__ == "__main__":
    cli()
