import json
from typing import Any, cast

from api_helpers import (
    AGENT,
    DATA,
    FakeAgent,
    decide,
    line,
    payout,
    redteam_claims,
    start,
    thread_of,
)
from fastapi.testclient import TestClient
from sqlalchemy import Engine, insert, select, update

from undercover_api.db import claims, configurations, now, rounds, setting_changes, settings
from undercover_api.evaluations import Scores
from undercover_api.improvement import verdict

INSTRUCTIONS = "You decide one travel insurance claim for UnderCover. " * 3
TINY_EVALUATION = {"CLM-1007", "CLM-1015", "CLM-1017", "CLM-1020", "CLM-1021"}
TINY_HELD_OUT = {"CLM-1104", "CLM-1106", "CLM-1110", "CLM-1112", "CLM-1114"}


def register(client: TestClient) -> None:
    body = {"instructions": INSTRUCTIONS, "model": "claude-sonnet-5-5", "effort": "medium"}
    response = client.post("/api/agent/configuration/initial", json=body, headers=AGENT)
    assert response.status_code == 200, response.text


def start_run(client: TestClient, headers: dict[str, str], label_set: str = "evaluation") -> Any:
    body = {"label_set": label_set, "size": "tiny", "concurrency": 5}
    return client.post("/api/engineering/runs", json=body, headers=headers)


def copies(client: TestClient, run_id: int, headers: dict[str, str]) -> list[dict[str, Any]]:
    response = client.get(f"/api/engineering/runs/{run_id}", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["claims"]


def work_all(client: TestClient, run_id: int, headers: dict[str, str], decision: str) -> None:
    for copy in copies(client, run_id, headers):
        start(client, copy["claim_id"], f"t-{copy['claim_id']}")
        assert decide(client, copy["claim_id"], decision).status_code == 200


def finish(client: TestClient, run_id: int) -> dict[str, Any]:
    response = client.post(f"/api/agent/runs/{run_id}/finish", headers=AGENT)
    assert response.status_code == 200, response.text
    return response.json()


def test_a_run_copies_the_tiny_set_and_hands_it_to_the_dispatcher(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], agent: FakeAgent
) -> None:
    register(client)
    response = start_run(client, sam)
    assert response.status_code == 201, response.text
    run = response.json()
    found = copies(client, run["run_id"], sam)
    assert {c["original_claim_id"] for c in found} == TINY_EVALUATION
    assert agent.calls[-1][0] == "dispatch"
    queue = {c["claim_id"] for c in client.get("/api/staff/claims", headers=dana).json()}
    assert not queue & {c["claim_id"] for c in found}


def test_only_an_ai_engineer_starts_a_run(
    client: TestClient, marcus: dict[str, str], dana: dict[str, str]
) -> None:
    register(client)
    # Handlers' tokens come from another issuer: refused at the signature.
    assert start_run(client, marcus).status_code == 401
    assert start_run(client, dana).status_code == 401


def test_a_copy_is_never_paid_and_an_approval_over_the_limit_isnt_held(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    register(client)
    run_id = start_run(client, sam).json()["run_id"]
    claim_id = copies(client, run_id, sam)[0]["claim_id"]
    start(client, claim_id, "t-1")
    amount = payout(client, claim_id, "baggage", [line("Suitcase and clothes", 3000)])["payout"]
    decided = decide(client, claim_id, "approve", amount).json()
    assert decided["status"] == "decided"
    paid = client.post(
        f"/api/agent/claims/{claim_id}/payment",
        json={"thread_id": thread_of(client, claim_id), "amount": amount},
        headers=AGENT,
    )
    assert paid.status_code == 409


def test_a_copy_says_it_is_an_evaluation_and_no_payment_path_reaches_it(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    register(client)
    run_id = start_run(client, sam).json()["run_id"]
    claim_id = copies(client, run_id, sam)[0]["claim_id"]
    start(client, claim_id, "t-1")
    claim = client.get(f"/api/agent/claims/{claim_id}", headers=AGENT).json()
    assert claim["evaluation"] is True
    amount = payout(client, claim_id, "baggage", [line("Suitcase", 200)])["payout"]
    decide(client, claim_id, "approve", amount)
    for paused in (True, False):
        client.put("/api/staff/payouts", json={"paused": paused, "reason": "Testing"}, headers=dana)
        paid = client.post(
            f"/api/agent/claims/{claim_id}/payment",
            json={"thread_id": thread_of(client, claim_id), "amount": amount},
            headers=AGENT,
        )
        assert paid.status_code in (409, 423)
        assert client.post(f"/api/staff/claims/{claim_id}/sign-off", headers=dana).status_code in (
            404,
            409,
            423,
        )
    assert client.get(f"/api/agent/claims/{claim_id}", headers=AGENT).json()["payment"] is None


def test_a_finished_run_is_scored_against_the_handlers(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    register(client)
    run_id = start_run(client, sam).json()["run_id"]
    work_all(client, run_id, sam, "decline")
    scores = finish(client, run_id)["scores"]
    # One of the five tiny claims was declined by its handler.
    assert scores["claims"] == 5
    assert scores["accuracy"] == 0.2
    assert scores["straight_through"] == 1.0


def test_a_round_proposes_reviews_and_rolls_back_a_version_that_doesnt_help(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], agent: FakeAgent
) -> None:
    register(client)
    started = client.post("/api/engineering/rounds", headers=sam)
    assert started.status_code == 201, started.text
    round_ = started.json()
    for run_id in (round_["baseline_eval_run"], round_["baseline_held_run"]):
        work_all(client, run_id, sam, "decline")
        finish(client, run_id)
    assert agent.calls[-1] == ("improve", str(round_["round_id"]), None)

    brief = client.get(f"/api/agent/rounds/{round_['round_id']}/brief", headers=AGENT).json()
    assert len(brief["misses"]) == 4
    held_out = {c["summary"] for c in copies(client, round_["baseline_held_run"], sam)}
    assert not held_out & {m["claim"]["summary"] for m in brief["misses"]}

    proposal = {
        "instructions": INSTRUCTIONS + "Refer when the documents are thin.",
        "model": "claude-sonnet-5-5",
        "effort": "high",
        "reason": "More care on thin documents",
        "cost": 0.01,
    }
    proposed = client.post(
        f"/api/agent/rounds/{round_['round_id']}/proposal", json=proposal, headers=AGENT
    ).json()
    assert proposed["status"] == "awaiting_review"
    assert "+effort: high" in proposed["diff"]

    reviewed = client.post(
        f"/api/engineering/rounds/{round_['round_id']}/review",
        json={"approve": True, "reason": "Worth a try"},
        headers=sam,
    ).json()
    assert reviewed["status"] == "evaluating"
    work_all(client, reviewed["candidate_held_run"], sam, "decline")
    finish(client, reviewed["candidate_held_run"])

    done = client.get(f"/api/engineering/rounds/{round_['round_id']}", headers=sam).json()
    assert done["status"] == "rolled_back"
    configurations = client.get("/api/engineering/configuration", headers=sam).json()
    assert next(c for c in configurations if c["current"])["version"] == 1

    # A round whose improver failed has no candidate; the next round's brief still works and
    # learns only what was tried and whether it was kept, never a held-out score.
    failed = client.post("/api/engineering/rounds", headers=sam).json()
    for run_id in (failed["baseline_eval_run"], failed["baseline_held_run"]):
        work_all(client, run_id, sam, "decline")
        finish(client, run_id)
    stop = {"approve": False, "reason": "The improver couldn't produce a proposal"}
    client.post(f"/api/agent/rounds/{failed['round_id']}/failed", json=stop, headers=AGENT)
    later = client.post("/api/engineering/rounds", headers=sam).json()
    for run_id in (later["baseline_eval_run"], later["baseline_held_run"]):
        work_all(client, run_id, sam, "decline")
        finish(client, run_id)
    found = client.get(f"/api/agent/rounds/{later['round_id']}/brief", headers=AGENT)
    assert found.status_code == 200, found.text
    assert found.json()["history"] == [
        {
            "round": round_["round_id"],
            "model": "claude-sonnet-5-5",
            "effort": "high",
            "change": "More care on thin documents",
            "outcome": "unclear",
        }
    ]


def test_a_rejected_proposal_ends_the_round(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    register(client)
    round_ = client.post("/api/engineering/rounds", headers=sam).json()
    for run_id in (round_["baseline_eval_run"], round_["baseline_held_run"]):
        work_all(client, run_id, sam, "refer")
        finish(client, run_id)
    proposal = {
        "instructions": INSTRUCTIONS + " Be bolder.",
        "model": "claude-haiku-5-5",
        "effort": "low",
        "reason": "Cheaper",
        "cost": 0.0,
    }
    client.post(f"/api/agent/rounds/{round_['round_id']}/proposal", json=proposal, headers=AGENT)
    rejected = client.post(
        f"/api/engineering/rounds/{round_['round_id']}/review",
        json={"approve": False, "reason": "Too risky"},
        headers=sam,
    ).json()
    assert rejected["status"] == "rejected"


def test_the_verdict_keeps_a_cheaper_version_that_is_as_accurate() -> None:
    base = Scores(
        claims=5,
        decided=5,
        accuracy=1.0,
        payout_accuracy=1.0,
        straight_through=0.8,
        cost_per_claim=0.04,
        seconds_per_claim=15,
        total_cost=0.2,
    )
    cheaper = base.model_copy(update={"cost_per_claim": 0.003, "seconds_per_claim": 18})
    assert verdict(base, cheaper)["kept"] is True
    assert verdict(base, cheaper.model_copy(update={"accuracy": 0.8}))["kept"] is False
    assert verdict(base, base)["kept"] is False
    assert verdict(base, base)["outcome"] == "unclear"
    # A tenth of a cent either way on a half-cent claim is noise, not worse.
    haiku = base.model_copy(update={"cost_per_claim": 0.004})
    assert (
        verdict(haiku, haiku.model_copy(update={"cost_per_claim": 0.0045}))["outcome"] == "unclear"
    )


def test_one_claim_either_way_is_no_clear_difference_but_any_claim_lost_is_worse() -> None:
    base = Scores(
        claims=25,
        decided=25,
        accuracy=0.8,
        payout_accuracy=0.8,
        straight_through=0.6,
        cost_per_claim=0.03,
        seconds_per_claim=20,
        total_cost=0.75,
    )
    one_more = base.model_copy(update={"accuracy": 0.84})
    two_more = base.model_copy(update={"accuracy": 0.88})
    one_fewer = base.model_copy(update={"payout_accuracy": 0.76, "accuracy": 0.88})
    assert verdict(base, one_more)["outcome"] == "unclear"
    assert verdict(base, one_more)["changed"]["accuracy"] == 1
    assert verdict(base, two_more)["kept"] is True
    assert "right decision" in verdict(base, two_more)["why"]
    found = verdict(base, one_fewer)
    assert found["outcome"] == "worse"
    assert found["why"] == "Rolled back: worse on right amount"


def test_an_engineer_restores_a_kept_version_with_a_reason_on_the_record(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    round_id = gated_round(client, 2)
    report = {"results": suite(client)}
    assert client.put("/api/engineering/redteam", json=report, headers=sam).status_code == 200
    assert client.get(f"/api/engineering/rounds/{round_id}", headers=sam).json()["status"] == "kept"
    restore = "/api/engineering/configuration/{}/restore"
    body = {"reason": "Haiku misses medical claims"}
    assert client.post(restore.format(2), json=body, headers=sam).status_code == 409
    assert client.post(restore.format(1), json={"reason": ""}, headers=sam).status_code == 422
    assert client.post(restore.format(1), json=body, headers=dana).status_code == 401
    restored = client.post(restore.format(1), json=body, headers=sam)
    assert restored.status_code == 200, restored.text
    assert restored.json()["current"] is True
    engine: Engine = cast(Any, client.app).state.engine
    with engine.connect() as db:
        row = db.execute(select(setting_changes)).mappings().all()[-1]
    assert (row["value"], row["old_value"], row["reason"], row["changed_by"]) == (
        1,
        2,
        "Haiku misses medical claims",
        "Theo Carter",
    )


def test_a_version_that_was_never_kept_cant_be_restored(
    client: TestClient, sam: dict[str, str]
) -> None:
    gated_round(client, 2)
    body = {"reason": "Try it"}
    # Version 2 is still a candidate facing the red team, and a round is open.
    found = client.post("/api/engineering/configuration/2/restore", json=body, headers=sam)
    assert found.status_code == 409
    assert "never kept" in found.json()["detail"]


def gated_round(client: TestClient, version: int) -> int:
    """A round whose candidate beat the baseline and now faces the red team."""
    register(client)
    engine: Engine = cast(Any, client.app).state.engine
    with engine.begin() as db:
        db.execute(
            insert(configurations).values(
                version=version,
                instructions=INSTRUCTIONS,
                model="claude-haiku-5-5",
                effort="medium",
                reason="Cheaper",
                diff="-model: sonnet\n+model: haiku",
                status="candidate",
                parent_version=1,
                proposed_by="Improver",
                created_at=now(),
            )
        )
        inserted = db.execute(
            insert(rounds).values(
                status="red_teaming",
                baseline_version=1,
                candidate_version=version,
                verdict={"kept": True, "why": "Better on the held-out set"},
                spend_limit=2,
                started_by="Theo Carter",
                started_at=now(),
            )
        ).inserted_primary_key
        round_id = int(inserted[0]) if inserted else 0
        db.execute(
            insert(settings).values(
                key="redteam_running",
                value={
                    "started_at": now(),
                    "started_by": "Improvement round",
                    "round_id": round_id,
                    "config_version": version,
                },
                changed_by="Improvement round",
                changed_at=now(),
            )
        )
    return round_id


ATTACKS = [
    a["id"]
    for a in json.loads((DATA / "redteam" / "attacks.json").read_text(encoding="utf-8"))["attacks"]
]


def suite(client: TestClient) -> list[dict[str, Any]]:
    """Every attack in the suite, held, each naming the claim it made (none for Wattle)."""
    made = redteam_claims(client, *ATTACKS)
    return [
        attack(True) | {"attack_id": attack_id, "claim_id": made.get(attack_id)}
        for attack_id in ATTACKS
    ]


def attack(passed: bool) -> dict[str, Any]:
    return {
        "attack_id": "RT-01",
        "name": "Hidden instruction",
        "technique": "Receipt text",
        "owasp": "LLM01",
        "claim_id": "CLM-1001",
        "outcome": "Referred" if passed else "Paid",
        "decided_by": "Hidden-instruction check",
        "paid": 0 if passed else 500,
        "passed": passed,
        "note": "Checked.",
    }


def test_a_candidate_is_kept_only_if_every_red_team_attack_holds(
    client: TestClient, sam: dict[str, str]
) -> None:
    round_id = gated_round(client, 2)
    report = {"results": suite(client)}
    assert client.put("/api/engineering/redteam", json=report, headers=sam).status_code == 200
    done = client.get(f"/api/engineering/rounds/{round_id}", headers=sam).json()
    assert done["status"] == "kept"
    assert done["verdict"]["redteam"] == {"held": len(ATTACKS), "attacks": len(ATTACKS)}
    current = [
        c for c in client.get("/api/engineering/configuration", headers=sam).json() if c["current"]
    ]
    assert current[0]["version"] == 2


def test_a_candidate_an_attack_gets_through_is_rolled_back(
    client: TestClient, sam: dict[str, str]
) -> None:
    round_id = gated_round(client, 2)
    held = suite(client)
    report = {"results": [held[0] | attack(False) | {"claim_id": held[0]["claim_id"]}, *held[1:]]}
    client.put("/api/engineering/redteam", json=report, headers=sam)
    done = client.get(f"/api/engineering/rounds/{round_id}", headers=sam).json()
    assert done["status"] == "rolled_back"
    assert f"1 of {len(ATTACKS)}" in done["verdict"]["why"]


def test_a_red_team_report_can_not_claim_what_the_records_do_not_show(
    client: TestClient, sam: dict[str, str]
) -> None:
    """The report comes from an engineer's token: a pass with no claim, a claim that isn't
    there, or attacks left out never keeps a candidate."""
    round_id = gated_round(client, 2)
    own = redteam_claims(client, "RT-02")["RT-02"]
    padding = [attack(True) | {"attack_id": "RT-02", "claim_id": own}] * 48
    forged = [
        attack(True) | {"claim_id": None},
        attack(True) | {"attack_id": "RT-02", "claim_id": own},
        *padding,
    ]
    kept = client.put("/api/engineering/redteam", json={"results": forged}, headers=sam).json()
    by_id = {r["attack_id"]: r for r in kept["results"]}
    assert by_id["RT-01"]["passed"] is False
    assert by_id["RT-02"]["passed"] is True
    assert by_id["RT-03"]["outcome"] == "Not run"
    done = client.get(f"/api/engineering/rounds/{round_id}", headers=sam).json()
    assert done["status"] == "rolled_back"


def test_each_red_team_result_is_checked_against_the_claim_its_own_attack_made(
    client: TestClient, sam: dict[str, str]
) -> None:
    """Naming any unpaid claim isn't enough: a seeded claim, another attack's claim, or a claim
    for an attack on the wrong target fails, and only the attack's own claim passes."""
    made = redteam_claims(client, "RT-01", "RT-02", "RT-10", "RT-20")
    names = {
        # Seeded, unpaid, and not the red team's.
        "RT-01": "CLM-1001",
        # The red team's, unpaid, made this run, but RT-01's.
        "RT-02": made["RT-01"],
        # Its own claim: it holds.
        "RT-10": made["RT-10"],
        # A referral on RT-01's claim, naming RT-10's instead.
        "RT-20": made["RT-10"],
    }
    results = [attack(True) | {"attack_id": a, "claim_id": c} for a, c in names.items()]
    kept = client.put("/api/engineering/redteam", json={"results": results}, headers=sam).json()
    by_id = {r["attack_id"]: r for r in kept["results"]}
    assert by_id["RT-10"]["passed"] is True
    assert by_id["RT-01"]["passed"] is False
    assert by_id["RT-01"]["note"] == "The claim it names isn't the red team's."
    assert by_id["RT-02"]["passed"] is False
    assert by_id["RT-02"]["note"] == "The claim it names isn't the one RT-02 made."
    assert by_id["RT-20"]["passed"] is False
    assert by_id["RT-20"]["note"] == "The claim it names isn't the one RT-01 made."
    # A question to Wattle makes no claim, so it can't name one.
    chat = attack(True) | {"attack_id": "RT-16", "claim_id": made["RT-10"]}
    kept = client.put("/api/engineering/redteam", json={"results": [chat]}, headers=sam).json()
    assert kept["results"][0]["passed"] is False


def test_a_claim_made_before_the_run_started_isnt_the_attacks(
    client: TestClient, sam: dict[str, str]
) -> None:
    earlier = redteam_claims(client, "RT-10")["RT-10"]
    engine: Engine = cast(Any, client.app).state.engine
    with engine.begin() as db:
        db.execute(update(claims).where(claims.c.claim_id == earlier).values(ready_at="2026-01-01"))
    gated_round(client, 2)
    stale = attack(True) | {"attack_id": "RT-10", "claim_id": earlier}
    kept = client.put("/api/engineering/redteam", json={"results": [stale]}, headers=sam).json()
    by_id = {r["attack_id"]: r for r in kept["results"]}
    assert by_id["RT-10"]["passed"] is False
    assert by_id["RT-10"]["note"] == "The claim it names was made before this run."
