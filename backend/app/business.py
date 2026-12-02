"""Isolated reference applications with explicit, reproducible business defects."""

import asyncio
from dataclasses import dataclass
from typing import Literal

from fastapi import FastAPI

Scenario = Literal[
    "duplicate_payment",
    "negative_inventory",
    "orphan_payment",
    "unreleased_reservation",
    "lost_update",
    "duplicate_webhook",
    "out_of_order_event",
    "wallet_double_debit",
    "wallet_ledger_mismatch",
]
Fixture = Literal["checkout", "wallet"]


@dataclass(frozen=True)
class Workload:
    fixture: Fixture
    requests: tuple[str, ...]
    observation: str
    operator: Literal["eq", "ge"]
    expected: int
    parallel: bool = False


WORKLOADS: dict[Scenario, Workload] = {
    "duplicate_payment": Workload(
        "checkout", ("/checkout/1", "/checkout/1"), "payments", "eq", 1, True
    ),
    "negative_inventory": Workload(
        "checkout", ("/checkout/1?quantity=11",), "stock", "ge", 0
    ),
    "orphan_payment": Workload(
        "checkout", ("/checkout/1?order_fails=true",), "orphan_payments", "eq", 0
    ),
    "unreleased_reservation": Workload(
        "checkout", ("/checkout/1?payment_fails=true",), "reservations", "eq", 0
    ),
    "lost_update": Workload(
        "checkout", ("/restock", "/restock"), "stock", "eq", 12, True
    ),
    "duplicate_webhook": Workload(
        "checkout",
        ("/webhooks/1?sequence=1", "/webhooks/1?sequence=1"),
        "webhook_processed",
        "eq",
        1,
        True,
    ),
    "out_of_order_event": Workload(
        "checkout",
        ("/webhooks/2?sequence=2", "/webhooks/1?sequence=1"),
        "webhook_sequence",
        "eq",
        2,
    ),
    "wallet_double_debit": Workload(
        "wallet", ("/transfers/1", "/transfers/1"), "wallet_total", "eq", 200, True
    ),
    "wallet_ledger_mismatch": Workload(
        "wallet", ("/transfers/1",), "ledger_drift", "eq", 0
    ),
}


def ecommerce(defect: Scenario | None) -> FastAPI:
    app = FastAPI(openapi_url=None)
    lock = asyncio.Lock()
    both_read = asyncio.Event()
    reads = 0
    stock = 10
    orders: set[int] = set()
    payments: list[int] = []
    reservations: dict[int, int] = {}
    webhook_ids: set[int] = set()
    processed = 0
    sequence_seen = 0

    @app.post("/checkout/{order_id}")
    async def checkout(
        order_id: int,
        quantity: int = 1,
        payment_fails: bool = False,
        order_fails: bool = False,
    ) -> dict[str, bool]:
        nonlocal stock
        async with lock:
            if order_id in orders:
                if defect == "duplicate_payment":
                    payments.append(order_id)
                return {"accepted": True}
            if quantity < 1 or (stock < quantity and defect != "negative_inventory"):
                return {"accepted": False}
            stock -= quantity
            reservations[order_id] = quantity
            if payment_fails:
                if defect != "unreleased_reservation":
                    stock += reservations.pop(order_id)
                return {"accepted": False}
            payments.append(order_id)
            if order_fails:
                stock += reservations.pop(order_id)
                if defect != "orphan_payment":
                    payments.remove(order_id)
                return {"accepted": False}
            orders.add(order_id)
            reservations.pop(order_id)
            return {"accepted": True}

    @app.post("/restock")
    async def restock() -> dict[str, bool]:
        nonlocal reads, stock
        if defect == "lost_update":
            before = stock
            reads += 1
            if reads == 2:
                both_read.set()
            await both_read.wait()
            stock = before + 1
        else:
            async with lock:
                stock += 1
        return {"accepted": True}

    @app.post("/webhooks/{event_id}")
    async def webhook(event_id: int, sequence: int) -> dict[str, bool]:
        nonlocal processed, sequence_seen
        async with lock:
            if event_id in webhook_ids and defect != "duplicate_webhook":
                return {"accepted": True}
            webhook_ids.add(event_id)
            processed += 1
            sequence_seen = (
                sequence
                if defect == "out_of_order_event"
                else max(sequence_seen, sequence)
            )
        return {"accepted": True}

    @app.get("/observations")
    async def observe() -> dict[str, int]:
        async with lock:
            return {
                "stock": stock,
                "orders": len(orders),
                "payments": len(payments),
                "orphan_payments": sum(payment not in orders for payment in payments),
                "reservations": len(reservations),
                "webhook_processed": processed,
                "webhook_sequence": sequence_seen,
            }

    return app


def wallet(defect: Scenario | None) -> FastAPI:
    app = FastAPI(openapi_url=None)
    lock = asyncio.Lock()
    balance = {"source": 100, "destination": 100}
    ledger: dict[int, tuple[int, int]] = {}
    amount = 10

    @app.post("/transfers/{transfer_id}")
    async def transfer(transfer_id: int) -> dict[str, bool]:
        async with lock:
            if transfer_id in ledger:
                if defect == "wallet_double_debit":
                    balance["source"] -= amount
                return {"accepted": True}
            if balance["source"] < amount:
                return {"accepted": False}
            balance["source"] -= amount
            balance["destination"] += amount
            ledger[transfer_id] = (
                -amount,
                amount - 1 if defect == "wallet_ledger_mismatch" else amount,
            )
            return {"accepted": True}

    @app.get("/observations")
    async def observe() -> dict[str, int]:
        async with lock:
            source_expected = 100 + sum(debit for debit, credit in ledger.values())
            destination_expected = 100 + sum(
                credit for debit, credit in ledger.values()
            )
            return {
                "wallet_total": sum(balance.values()),
                "ledger_drift": abs(source_expected - balance["source"])
                + abs(destination_expected - balance["destination"]),
            }

    return app
