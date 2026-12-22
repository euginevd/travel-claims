"""Two requests at the same moment on PostgreSQL: the second waits for the first and then sees
what it did. SQLite runs one writer at a time, so these run only on PostgreSQL (CI does)."""

import threading
from collections.abc import Callable

import pytest
from api_helpers import decide, start
from conftest import POSTGRES_URL
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import Connection, Engine, func, select

from undercover_api.account import claim_delay
from undercover_api.db import claims, decisions, make_engine, payments
from undercover_api.main import override_decision
from undercover_api.models import Customer, DecisionKind, Handler, OverrideRequest

pytestmark = pytest.mark.skipif(not POSTGRES_URL, reason="SQLite runs one writer at a time")

DANA = Handler(
    handler_id="HND-01",
    name="Dana Whitfield",
    role="Senior Claims Handler",
    email="dana.whitfield@undercover.example",
    can_approve_over_limit=True,
)
OLIVER = Customer(customer_id="CUS-3005", name="Oliver Grant", email="oliver.grant@example.com")


def second_waits_for_first(
    engine: Engine, first: Callable[[Connection], object], second: Callable[[Connection], object]
) -> list[int]:
    """Run the first as a request does, the second beside it before the first commits, and say
    how the second ended: 200, or the status it was refused with. A route may commit part way
    (a rate limit's count), so each commits at its end as the api's requests do."""
    outcome: list[int] = []

    def run_second() -> None:
        with engine.connect() as db:
            try:
                second(db)
                db.commit()
                outcome.append(200)
            except HTTPException as error:
                db.rollback()
                outcome.append(error.status_code)

    with engine.connect() as db:
        first(db)
        other = threading.Thread(target=run_second)
        other.start()
        other.join(timeout=1)
        db.commit()
    other.join(timeout=10)
    return outcome


def test_two_overrides_at_once_never_change_a_claim_just_paid(
    client: TestClient, database_url: str
) -> None:
    """Without the claim's row locked, the decline read "not paid" before the approval committed,
    then replaced the paid approval with a decline."""
    start(client, "CLM-1001")
    assert decide(client, "CLM-1001", "decline").status_code == 200
    approve = OverrideRequest(
        decision=DecisionKind.APPROVE, payout=150.0, reason_code="evidence", note="Receipt ok"
    )
    decline = OverrideRequest(
        decision=DecisionKind.DECLINE, payout=0, reason_code="other", note="Not covered"
    )
    engine = make_engine(database_url)
    try:
        outcome = second_waits_for_first(
            engine,
            lambda db: override_decision("CLM-1001", approve, DANA, db),
            lambda db: override_decision("CLM-1001", decline, DANA, db),
        )
        assert outcome == [409]
        with engine.connect() as db:
            kept = db.execute(
                select(decisions.c.decision).where(decisions.c.claim_id == "CLM-1001")
            ).scalar_one()
            paid = db.execute(
                select(payments.c.amount).where(payments.c.claim_id == "CLM-1001")
            ).scalar_one()
        assert (kept, paid) == ("approve", 150.0)
    finally:
        engine.dispose()


def test_one_flight_delay_is_claimed_once_when_tapped_twice_at_once(database_url: str) -> None:
    """Without the policy's row locked, each tap saw no claim for the flight and made one."""
    engine = make_engine(database_url)
    try:
        outcome = second_waits_for_first(
            engine,
            lambda db: claim_delay("FL-2006-2", OLIVER, db),
            lambda db: claim_delay("FL-2006-2", OLIVER, db),
        )
        assert outcome == [409]
        with engine.connect() as db:
            made = db.execute(
                select(func.count())
                .select_from(claims)
                .where(
                    claims.c.customer_id == OLIVER.customer_id, claims.c.summary.like("%UL 503%")
                )
            ).scalar_one()
        assert made == 1
    finally:
        engine.dispose()
