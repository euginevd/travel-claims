"""The daily budget: once today's model spend reaches it, every way of starting the agent or an
assistant is refused, the agent switch goes off, and the audit log says why."""

from typing import Any, cast

import pytest
from api_helpers import AGENT, MAYA, FakeAgent, sign_in
from fastapi.testclient import TestClient
from sqlalchemy import Engine, insert, select
from test_evaluations import copies, register, start_run

from undercover_api.db import claims, model_calls, now, setting_changes

QUESTION = {"question": "What does my policy cover?"}
COMPARE = {"picks": [{"model": "claude-haiku-5-5", "effort": "low"}], "size": "tiny", "repeats": 1}
# Every route that starts a model call: who asks, how, where, with what.
STARTS: list[tuple[str, str, str, dict[str, Any] | None]] = [
    ("dana", "post", "/api/staff/claims/CLM-1002/work", None),
    ("dana", "post", "/api/staff/claims/CLM-1002/retry", None),
    ("dana", "post", "/api/staff/claims/CLM-1002/send-back", {"note": "Check the receipt"}),
    ("dana", "post", "/api/staff/dispatches", {"concurrency": 2}),
    ("dana", "put", "/api/staff/agent", {"on": True, "reason": "Back on"}),
    ("dana", "post", "/api/staff/claims/CLM-1002/letter/draft", None),
    ("agent", "post", "/api/agent/claims/CLM-1002/start", {"thread_id": "thread-9"}),
    ("agent", "post", "/api/agent/claims/CLM-1002/recover", None),
    ("customer", "post", "/api/customer/ask", QUESTION),
    ("sam", "post", "/api/engineering/ask", QUESTION),
    ("sam", "post", "/api/engineering/redteam/runs", None),
    (
        "sam",
        "post",
        "/api/engineering/runs",
        {"label_set": "evaluation", "size": "tiny", "concurrency": 2},
    ),
    ("sam", "post", "/api/engineering/shadow", {"version": 1}),
    ("sam", "post", "/api/engineering/runs/1/resume", None),
    ("sam", "post", "/api/engineering/rounds", None),
    ("sam", "post", "/api/engineering/compare", COMPARE),
    (
        "sam",
        "post",
        "/api/engineering/compare/propose",
        {"model": "claude-haiku-5-5", "effort": "low"},
    ),
]


def spend(client: TestClient, dollars: float) -> None:
    """A live claim's model call that cost this much today."""
    engine = cast(Engine, cast(Any, client.app).state.engine)
    with engine.begin() as db:
        db.execute(
            insert(model_calls).values(
                claim_id="CLM-1001",
                thread_id="thread-1",
                model="claude-sonnet-5-5",
                input_tokens=1000,
                output_tokens=1000,
                cost=dollars,
                created_at=now(),
            )
        )


@pytest.mark.parametrize(("who", "method", "path", "body"), STARTS)
def test_past_the_budget_nothing_that_calls_a_model_starts(  # noqa: PLR0913, PLR0917 - the case
    client: TestClient,
    agent: FakeAgent,
    dana: dict[str, str],
    sam: dict[str, str],
    who: str,
    method: str,
    path: str,
    body: dict[str, Any] | None,
) -> None:
    register(client)
    turned_on = client.put("/api/staff/agent", json={"on": True, "reason": "Demo"}, headers=dana)
    assert turned_on.status_code == 200
    spend(client, 5.0)
    headers = {"dana": dana, "sam": sam, "agent": AGENT}.get(who) or sign_in(
        client, MAYA, role="customer"
    )
    refused = client.request(method, path, json=body, headers=headers)
    assert refused.status_code == 429, refused.text
    assert "budget of A$5.00" in refused.json()["detail"]
    asked = [call for call in agent.calls if call[0] != "watch"]
    assert asked == []
    assert agent.questions == agent.explained == agent.letters == []
    switch = client.get("/api/staff/agent", headers=dana).json()
    assert (switch["on"], switch["changed_by"]) == (False, "Budget guard")
    engine = cast(Engine, cast(Any, client.app).state.engine)
    with engine.connect() as db:
        status = db.execute(
            select(claims.c.status).where(claims.c.claim_id == "CLM-1002")
        ).scalar_one()
        reasons = db.execute(
            select(setting_changes.c.reason).where(setting_changes.c.changed_by == "Budget guard")
        ).scalars()
        assert list(reasons) == ["Daily budget of A$5.00 reached"]
    assert status == "waiting"


def test_a_draft_past_the_budget_is_refused(client: TestClient, agent: FakeAgent) -> None:
    maya = sign_in(client, MAYA, role="customer")
    spend(client, 5.0)
    form = {"policy_id": "POL-2001", "text": "My bag was lost"}
    refused = client.post("/api/customer/drafts", data=form, headers=maya)
    assert refused.status_code == 429, refused.text
    assert agent.drafts == []


def test_under_the_budget_the_agent_starts(client: TestClient, dana: dict[str, str]) -> None:
    spend(client, 4.99)
    worked = client.post("/api/staff/claims/CLM-1002/work", headers=dana)
    assert worked.status_code == 200, worked.text


def test_an_evaluation_copy_already_running_finishes_past_the_budget(
    client: TestClient, sam: dict[str, str]
) -> None:
    """The budget counts live spend; a run has its own limit, so its copies still start."""
    register(client)
    run = start_run(client, sam).json()
    spend(client, 5.0)
    copy = copies(client, run["run_id"], sam)[0]["claim_id"]
    started = client.post(
        f"/api/agent/claims/{copy}/start", json={"thread_id": "thread-e"}, headers=AGENT
    )
    assert started.status_code == 200, started.text
