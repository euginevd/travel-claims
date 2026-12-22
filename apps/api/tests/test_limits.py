"""Rate limits counted in the database: every api process shares one count, and new claims,
work, retries and letters have limits of their own."""

from datetime import UTC, datetime
from typing import Any, cast

import pytest
from api_helpers import ATTACKS, MAYA, OLIVER, FakeAgent, decide, redteam_claims, sign_in, start
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import Engine, insert, select
from test_portal import NEW_CLAIM

from undercover_api.db import make_engine, rate_counts
from undercover_api.limits import LETTERS, NEW_CLAIMS, WORK, Limit, refuse_past
from undercover_api.redteam import REDTEAM_CUSTOMER

THREE = Limit("test", 3, "Three an hour")


def this_hour() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H")


def used_up(client: TestClient, limit: Limit, who: str) -> None:
    """Count this hour as full for this person, as if they'd done it every time allowed."""
    engine = cast(Engine, cast(Any, client.app).state.engine)
    with engine.begin() as db:
        db.execute(
            insert(rate_counts).values(
                key=f"{limit.kind}:{who}", hour=this_hour(), times=limit.per_hour
            )
        )


def test_two_api_processes_share_one_count(database_url: str) -> None:
    """Each process has its own engine and connections; the count is the database's."""
    first, second = make_engine(database_url), make_engine(database_url)
    try:
        for engine in (first, second, first):
            with engine.connect() as db:
                refuse_past(db, THREE, "CUS-3001")
        for engine in (first, second):
            with engine.connect() as db, pytest.raises(HTTPException) as refused:
                refuse_past(db, THREE, "CUS-3001")
            assert refused.value.status_code == 429
        with second.connect() as db:
            refuse_past(db, THREE, "CUS-3005")
            times = db.execute(
                select(rate_counts.c.times).where(rate_counts.c.key == "test:CUS-3001")
            ).scalar_one()
        assert times == 5
    finally:
        first.dispose()
        second.dispose()


def test_a_count_from_an_earlier_hour_is_dropped(database_url: str) -> None:
    engine = make_engine(database_url)
    try:
        with engine.begin() as db:
            db.execute(
                insert(rate_counts).values(key="test:CUS-3001", hour="2026-01-01T00", times=9)
            )
        with engine.connect() as db:
            refuse_past(db, THREE, "CUS-3001")
            hours = db.execute(
                select(rate_counts.c.hour, rate_counts.c.times).where(
                    rate_counts.c.key == "test:CUS-3001"
                )
            ).all()
        assert [tuple(row) for row in hours] == [(this_hour(), 1)]
    finally:
        engine.dispose()


def test_new_claims_are_limited_per_customer(client: TestClient) -> None:
    maya = sign_in(client, MAYA, role="customer")
    oliver = sign_in(client, OLIVER, role="customer")
    used_up(client, NEW_CLAIMS, "CUS-3001")
    refused = client.post("/api/customer/claims", json=NEW_CLAIM, headers=maya)
    assert refused.status_code == 429
    assert "new claims" in refused.json()["detail"]
    used_up(client, NEW_CLAIMS, "CUS-3005")
    delay = client.post("/api/customer/delays/FL-2006-2/claim", headers=oliver)
    assert delay.status_code == 429


def test_a_red_team_run_files_every_attack_however_many_and_only_it(client: TestClient) -> None:
    """A run files one claim per attack (31 today), so the red team's own account isn't held to
    20 an hour; a real customer still is (above)."""
    used_up(client, NEW_CLAIMS, REDTEAM_CUSTOMER)
    filed = redteam_claims(client, *(str(a["id"]) for a in ATTACKS if a.get("claim")))
    assert len(set(filed.values())) > NEW_CLAIMS.per_hour


def test_work_and_retry_share_a_limit_per_handler(
    client: TestClient, agent: FakeAgent, dana: dict[str, str], marcus: dict[str, str]
) -> None:
    used_up(client, WORK, "HND-01")
    assert client.post("/api/staff/claims/CLM-1002/work", headers=dana).status_code == 429
    assert client.post("/api/staff/claims/CLM-1002/retry", headers=dana).status_code == 429
    assert agent.calls == []
    # Another handler has a count of their own.
    assert client.post("/api/staff/claims/CLM-1002/work", headers=marcus).status_code == 200


def test_letters_are_limited_per_handler(
    client: TestClient, agent: FakeAgent, dana: dict[str, str]
) -> None:
    start(client, "CLM-1001")
    assert decide(client, "CLM-1001", "decline").status_code == 200
    used_up(client, LETTERS, "HND-01")
    refused = client.post("/api/staff/claims/CLM-1001/letter/draft", headers=dana)
    assert refused.status_code == 429
    assert agent.letters == []
