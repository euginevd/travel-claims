"""A handler deciding a claim the agent hasn't worked, the fallback while it's off or down: the
same limits, reason codes, audit entries and payment as deciding a referral, and never a claim
the agent and a handler both decide."""

from datetime import UTC, datetime, timedelta
from typing import Any, cast

from api_helpers import AGENT, decide, start
from fastapi.testclient import TestClient
from sqlalchemy import select, update

from undercover_api.db import claim_overrides, claims
from undercover_api.live import disagreed_on

APPROVE = {"decision": "approve", "payout": 150.0, "reason_code": "evidence", "note": "Receipt ok"}
DECLINE = {"decision": "decline", "payout": 0, "reason_code": "policy_wording", "note": "Excluded"}


def by_hand(client: TestClient, claim_id: str, body: dict[str, Any], who: dict[str, str]) -> Any:
    return client.post(f"/api/staff/claims/{claim_id}/decide", json=body, headers=who)


def claim(client: TestClient, claim_id: str, who: dict[str, str]) -> Any:
    return client.get(f"/api/staff/claims/{claim_id}", headers=who).json()


def stall(client: TestClient, claim_id: str) -> None:
    """Leave a claim in progress with its heartbeat long gone, as a crashed agent does."""
    gone = (datetime.now(UTC) - timedelta(minutes=10)).isoformat(timespec="seconds")
    engine = cast(Any, client.app).state.engine
    with engine.begin() as db:
        db.execute(update(claims).where(claims.c.claim_id == claim_id).values(heartbeat_at=gone))


def test_a_handler_approves_a_waiting_claim_within_the_limit(
    client: TestClient, marcus: dict[str, str], sam: dict[str, str]
) -> None:
    done = by_hand(client, "CLM-1001", APPROVE, marcus)
    assert done.status_code == 200, done.text
    body = done.json()
    assert body["status"] == "decided"
    decision = body["decision"]
    assert (decision["decision"], decision["payout"]) == ("approve", 150.0)
    assert decision["decided_by"] == decision["signed_off_by"] == "Marcus Oyelaran"
    assert decision["override"]["reason_code"] == "evidence"
    assert decision["override"]["previous_decision"] is None
    assert decision["calculation"] is None
    # Paid at once as the handler's sign-off, as a referral's approval is.
    assert body["payment"]["amount"] == 150.0
    assert body["payment"]["signed_off_by"] == "Marcus Oyelaran"
    # The same audit entries as a referral: the handler's decision and the payment, sealed.
    log = client.get("/api/engineering/audit", headers=sam).json()
    mine = [e for e in log if e["label"] == "CLM-1001"]
    entry = next(e for e in mine if e["kind"] == "decision")
    assert entry["change"] == "approve A$150.00"
    assert entry["by"] == "Marcus Oyelaran"
    assert entry["before"] is None
    assert entry["reason"].startswith("evidence: Receipt ok")
    assert any(e["kind"] == "payment" and e["by"] == "Marcus Oyelaran" for e in mine)
    assert client.get("/api/engineering/audit/chain", headers=sam).json()["intact"] is True
    steps = client.get("/api/staff/claims/CLM-1001/steps", headers=marcus).json()
    assert "decided the claim by hand, without the agent" in steps[-1]["content"]


def test_the_limits_of_a_referral_hold_for_a_claim_decided_by_hand(
    client: TestClient, dana: dict[str, str], marcus: dict[str, str]
) -> None:
    over = APPROVE | {"payout": 1100.0}
    assert by_hand(client, "CLM-1002", over, marcus).status_code == 403
    assert claim(client, "CLM-1002", marcus)["status"] == "waiting"
    # A senior handler may approve over the limit, but never more than was claimed.
    assert by_hand(client, "CLM-1002", APPROVE | {"payout": 2000.0}, dana).status_code == 422
    assert by_hand(client, "CLM-1002", over, dana).status_code == 200
    # Approve or decline: a referral would leave it where it is.
    refer = APPROVE | {"decision": "refer", "payout": 0}
    assert by_hand(client, "CLM-1003", refer, marcus).status_code == 422
    assert by_hand(
        client, "CLM-1003", DECLINE | {"reason_code": "made_up"}, marcus
    ).status_code == (422)
    declined = by_hand(client, "CLM-1003", DECLINE, marcus).json()
    assert declined["decision"]["decision"] == "decline"
    assert declined["payment"] is None
    # Decided once: the second decision, by anyone, is refused.
    assert by_hand(client, "CLM-1003", APPROVE, dana).status_code == 409


def test_a_waiting_claim_is_decided_by_hand_only_while_the_agent_is_off(
    client: TestClient, dana: dict[str, str], marcus: dict[str, str]
) -> None:
    on = {"on": True, "reason": "Back up"}
    assert client.put("/api/staff/agent", json=on, headers=dana).status_code == 200
    refused = by_hand(client, "CLM-1001", DECLINE, dana)
    assert refused.status_code == 409
    assert "switch it off" in refused.json()["detail"]
    # A stalled claim is the agent's failure, not its queue: decided by hand with it on.
    start(client, "CLM-1002")
    stall(client, "CLM-1002")
    assert by_hand(client, "CLM-1002", DECLINE, marcus).status_code == 200
    off = {"on": False, "reason": "Model down"}
    assert client.put("/api/staff/agent", json=off, headers=dana).status_code == 200
    assert by_hand(client, "CLM-1001", DECLINE, marcus).status_code == 200


def test_nothing_is_paid_by_hand_while_payouts_are_paused(
    client: TestClient, dana: dict[str, str], marcus: dict[str, str]
) -> None:
    paused = {"paused": True, "reason": "Agent outage"}
    assert client.put("/api/staff/payouts", json=paused, headers=dana).status_code == 200
    assert by_hand(client, "CLM-1001", APPROVE, marcus).status_code == 423
    # Refused whole: the claim is still waiting, with no decision.
    left = claim(client, "CLM-1001", marcus)
    assert (left["status"], left["decision"]) == ("waiting", None)
    assert by_hand(client, "CLM-1001", DECLINE, marcus).status_code == 200


def test_the_agent_cant_work_a_claim_a_handler_decided(
    client: TestClient, marcus: dict[str, str]
) -> None:
    assert by_hand(client, "CLM-1001", DECLINE, marcus).status_code == 200
    started = client.post(
        "/api/agent/claims/CLM-1001/start", json={"thread_id": "late"}, headers=AGENT
    )
    assert started.status_code == 409
    assert client.post("/api/staff/claims/CLM-1001/work", headers=marcus).status_code == 409
    # A late agent has no thread on this claim, so it sends the one it was started on.
    late = {"thread_id": "late", "decision": "approve", "payout": 150, "maker": "claim_agent"}
    late |= {"section": "Policy wording section 10", "reason": "The receipts support the claim."}
    decided = client.post("/api/agent/claims/CLM-1001/decision", json=late, headers=AGENT)
    assert decided.status_code == 409
    ready = client.get("/api/agent/queue/ready", headers=AGENT).json()
    assert "CLM-1001" not in ready["claim_ids"]


def test_a_handler_cant_decide_a_claim_the_agent_is_working(
    client: TestClient, marcus: dict[str, str]
) -> None:
    start(client, "CLM-1001")
    assert by_hand(client, "CLM-1001", DECLINE, marcus).status_code == 409
    # Once it has decided, it's the agent's decision: a senior overrides it, as before.
    decide(client, "CLM-1001", "decline")
    assert by_hand(client, "CLM-1001", APPROVE, marcus).status_code == 409


def test_a_stalled_claim_with_no_decision_is_decided_by_hand_and_the_agent_stays_out(
    client: TestClient, marcus: dict[str, str]
) -> None:
    start(client, "CLM-1001")
    stall(client, "CLM-1001")
    assert claim(client, "CLM-1001", marcus)["stalled"] is True
    assert by_hand(client, "CLM-1001", DECLINE, marcus).status_code == 200
    # The agent coming back on its old thread finds the claim decided.
    beat = {"thread_id": "thread-1"}
    path = "/api/agent/claims/CLM-1001"
    assert client.post(f"{path}/heartbeat", json=beat, headers=AGENT).status_code == 409
    assert client.post(f"{path}/recover", headers=AGENT).status_code == 409
    assert decide(client, "CLM-1001", "approve", 150).status_code == 409
    assert client.post("/api/staff/claims/CLM-1001/retry", headers=marcus).status_code == 409
    assert claim(client, "CLM-1001", marcus)["decision"]["decided_by"] == "Marcus Oyelaran"


def test_a_decision_by_hand_isnt_counted_as_the_agents_or_against_it(
    client: TestClient, marcus: dict[str, str], sam: dict[str, str]
) -> None:
    week = client.get("/api/engineering/week", headers=sam).json()
    assert by_hand(client, "CLM-1001", APPROVE, marcus).status_code == 200
    assert client.get("/api/engineering/week", headers=sam).json() == week
    live = client.get("/api/engineering/live", headers=sam).json()
    assert live["disagreements"] == []
    assert sum(day["disagreements"] for day in live["series"]) == 0
    noticed = client.get("/api/staff/insights", headers=marcus).json()["noticed"]
    assert not any("kept" in insight["headline"] for insight in noticed)
    engine = cast(Any, client.app).state.engine
    with engine.connect() as db:
        kept = db.execute(select(claim_overrides.c.override)).scalar_one()
        # Not a disagreement an AI engineer can add to the evaluation set.
        assert not disagreed_on(db, "CLM-1001")
    assert kept["previous_decided_by"] is None
