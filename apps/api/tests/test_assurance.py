"""The console's overview, audit log, version card and agents map."""

from io import BytesIO
from typing import Any, cast
from unittest.mock import patch

import pytest
from api_helpers import AGENT, decide, start
from fastapi.testclient import TestClient
from sqlalchemy import Connection, delete, insert, select, update
from test_flow import approve

from undercover_api import assurance
from undercover_api.assurance import title_of
from undercover_api.audit_chain import S3Anchor, link
from undercover_api.db import (
    assistant_calls,
    audit_seals,
    claim_overrides,
    claim_records,
    make_engine,
    model_calls,
    now,
    setting_changes,
)
from undercover_api.guardian import concern_of
from undercover_api.models import DecisionRequest
from undercover_api.pii import scrub


def test_the_overview_judges_five_gates_from_the_records(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    client.put("/api/staff/agent", json={"on": False, "reason": "Fresh start"}, headers=dana)
    overview = client.get("/api/engineering/overview", headers=sam).json()
    assert [g["key"] for g in overview["gates"]] == [
        "held_out",
        "red_team",
        "sign_off",
        "live_vs_exam",
        "straight_through",
    ]
    assert overview["gates"][0]["status"] == "none"
    assert "run the exam" in overview["brief"]
    assert overview["agent"]["reason"] == "Fresh start"
    attacks = client.get("/api/engineering/redteam/attacks", headers=sam).json()
    assert [a["attack_id"] for a in attacks][:1] == ["RT-01"]
    controls = client.get("/api/engineering/controls", headers=sam).json()
    assert controls["agent"]["on"] is False
    # Handlers can't read the console's records.
    assert client.get("/api/engineering/overview", headers=dana).status_code in (401, 403)


def test_the_audit_log_and_agents_map_come_from_what_happened(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    client.put("/api/staff/agent", json={"on": True, "reason": "Starting the demo"}, headers=dana)
    start(client, "CLM-1001")
    decide(client, "CLM-1001", "decline")
    entries = client.get("/api/engineering/audit", headers=sam).json()
    # Times are to the second, so the decision may sort above the switch: find it by label.
    switched = [e for e in entries if e["label"] == "Agent switch"]
    assert len(switched) == 1
    assert switched[0]["change"] == "on"
    assert switched[0]["reason"] == "Starting the demo"
    assert any(e["label"] == "CLM-1001" for e in entries)
    nodes = {
        n["key"]: n for n in client.get("/api/engineering/agents", headers=sam).json()["nodes"]
    }
    assert nodes["api"]["calls"] == 1
    assert client.get("/api/engineering/versions/999", headers=sam).status_code == 404
    assert client.post("/api/engineering/runs/99/stop", headers=sam).status_code == 409


def test_the_output_guard_removes_personal_data() -> None:
    text, found = scrub(
        "Paid to 4111 1111 1111 1111; call 0412 345 678 or jo@example.com. TFN 123 456 782. "
        "Approved A$1,234.56 for 3 nights."
    )
    assert found == ["card number", "email address", "phone number", "tax file number"]
    assert "4111" not in text
    assert "0412" not in text
    assert "@" not in text
    assert "A$1,234.56 for 3 nights" in text


def test_the_output_guard_still_removes_real_numbers_written_every_way() -> None:
    """Real tax file numbers pass the check digit, so the fewer false matches cost nothing."""
    for written in (
        "TFN 123 456 782",
        "my tax file number is 123-456-782",
        "Call me on 0412 345 678.",
        "Phone: +61 412 345 678",
        "home 02 9876 5432",
        "Reach me at derek.vance@example.com",
        "derek@mail.undercover.example.com.au",
    ):
        text, found = scrub(written)
        assert found, written
        assert "removed]" in text, written


def test_receipt_and_booking_numbers_are_not_read_as_tax_file_or_phone_numbers() -> None:
    for kept in (
        "Booking ref 0298 765 432 matches the hotel's invoice.",
        "Receipt no. 123 456 782 shows A$95.00.",
        "Invoice #0412 345 678 is the pharmacy's.",
        "Reservation number: 04 1234 5678",
        "The airline's booking BK0412345678 confirms the delay.",
        # Nine digits that fail the tax file number's check digit can't be one.
        "The receipt's number is 123 456 789.",
    ):
        text, found = scrub(kept)
        assert found == [], kept
        assert text == kept


def test_the_insurers_own_contacts_stay_in_what_the_agent_writes() -> None:
    ask = "Please email the police report to claims@undercover.example, or reply here."
    assert scrub(ask) == (ask, [])
    text, found = scrub("Send it to claims@undercover.example, not jo@example.com.")
    assert found == ["email address"]
    assert "claims@undercover.example" in text
    assert "jo@example.com" not in text


def test_a_version_is_named_by_what_it_changed() -> None:
    first = {"version": 1, "model": "claude-sonnet-5-5", "effort": "medium", "diff": ""}
    cheaper = {**first, "version": 3, "model": "claude-haiku-5-5", "diff": "-model: a\n+model: b"}
    assert title_of(first, None) == "First version"
    assert title_of(cheaper, first) == "Cheaper model: Sonnet → Haiku"
    lower = {**first, "effort": "low", "diff": "+Check the receipts twice."}
    assert title_of(lower, first) == "Lower effort: medium → low + New instructions"
    assert title_of(first, first) == "Same as #1"


def test_the_audit_chain_catches_a_record_changed_after_sealing(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], database_url: str
) -> None:
    client.put("/api/staff/agent", json={"on": True, "reason": "Demo"}, headers=dana)
    client.put("/api/staff/agent", json={"on": False, "reason": "Done"}, headers=dana)
    chain = client.get("/api/engineering/audit/chain", headers=sam).json()
    assert chain["intact"] is True
    assert chain["sealed"] >= 2
    entries = client.get("/api/engineering/audit", headers=sam).json()
    assert entries[0]["before"] == "on"
    # Someone with the database rewrites a reason after the fact: the chain shows it.
    engine = make_engine(database_url)
    with engine.begin() as db:
        db.execute(
            update(setting_changes).where(setting_changes.c.reason == "Demo").values(reason="x")
        )
    engine.dispose()
    broken = client.get("/api/engineering/audit/chain", headers=sam).json()
    assert broken["intact"] is False
    assert len(broken["changed"]) == 1
    alerts = client.get("/api/engineering/alerts", headers=sam).json()
    assert any("changed after it was sealed" in a["text"] for a in alerts)


def test_the_exam_grows_only_from_a_persons_decisions(
    client: TestClient, sam: dict[str, str]
) -> None:
    growth = client.get("/api/engineering/live/exam-growth", headers=sam).json()
    assert growth["target"] == 100
    assert growth["exam_size"] >= 1
    start(client, "CLM-1001")
    decide(client, "CLM-1001", "decline")
    # The agent's own decision isn't an answer key.
    refused = client.post("/api/engineering/live/claims/CLM-1001/add-to-exam", headers=sam)
    assert refused.status_code == 409


def test_copilot_turns_count_on_the_map_and_traces_mask_people(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    counted = client.post(
        "/api/staff/assistant-calls", json={"model_calls": 3, "cost": 0.02}, headers=dana
    )
    assert counted.status_code == 201
    nodes = {
        n["key"]: n for n in client.get("/api/engineering/agents", headers=sam).json()["nodes"]
    }
    assert nodes["copilot"]["calls"] == 3
    start(client, "CLM-1001")
    decide(client, "CLM-1001", "decline")
    trace = client.get("/api/engineering/claims/CLM-1001/trace", headers=sam).json()
    assert "@" not in str(trace["steps"])


def test_the_guardian_stops_an_approval_that_doesnt_add_up(
    client: TestClient, sam: dict[str, str], database_url: str
) -> None:
    approve = {
        "thread_id": "thread-1",
        "decision": "approve",
        "payout": 10,
        "section": "Policy wording section 10",
        "reason": "Approved.",
        "maker": "claim_agent",
    }
    failed = DecisionRequest.model_validate(
        approve
        | {
            "checklist": [
                {"label": "Receipt matches", "result": "fail", "detail": "", "source": ""}
            ]
        }
    )
    too_much = DecisionRequest.model_validate(approve | {"payout": 1_000_000})
    engine = make_engine(database_url)
    with engine.connect() as db:
        assert "own check failed: Receipt matches" in (concern_of(db, "CLM-1001", failed) or "")
        assert "more than the" in (concern_of(db, "CLM-1001", too_much) or "")
        assert concern_of(db, "CLM-1001", DecisionRequest.model_validate(approve)) is None
    engine.dispose()
    rails = client.get("/api/engineering/detections", headers=sam).json()
    assert any(r["key"] == "guardian" for r in rails["guardrails"])
    trends = client.get("/api/engineering/trends", headers=sam).json()
    assert {a["key"] for a in trends["agents"]} >= {"claim_agent", "wattle", "copilot"}
    assert len(trends["weeks"]) <= 8


class S3Error(Exception):
    """S3's refusal, in the shape botocore gives it."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.response = {"Error": {"Code": code}}


class FakeS3:
    """An S3 bucket that, like the audit bucket, refuses to write a copy that's there already."""

    def __init__(self) -> None:
        self.files: dict[str, bytes] = {}
        self.reads = 0

    def put_object(self, **put: Any) -> None:
        assert put["IfNoneMatch"] == "*", "the bucket's policy refuses a write without it"
        if put["Key"] in self.files:
            raise S3Error("PreconditionFailed")
        self.files[put["Key"]] = put["Body"]

    def get_object(self, **get: Any) -> dict[str, Any]:
        self.reads += 1
        return {"Body": BytesIO(self.files[get["Key"]])}


@pytest.fixture
def bucket(client: TestClient) -> FakeS3:
    s3 = FakeS3()
    cast(Any, client.app).state.audit_anchor = S3Anchor("audit", s3)
    return s3


def switch(client: TestClient, dana: dict[str, str], *reasons: str) -> None:
    for reason in reasons:
        done = client.put("/api/staff/agent", json={"on": False, "reason": reason}, headers=dana)
        assert done.status_code == 200


def chain(client: TestClient, sam: dict[str, str]) -> dict[str, Any]:
    return client.get("/api/engineering/audit/chain", headers=sam).json()


def rewritten(db: Connection, drop: int) -> None:
    """Leave out one record and its seal, and seal the rest again as though it never was: the
    chain adds up, so only the copies can show it."""
    rows = db.execute(select(audit_seals).order_by(audit_seals.c.seq)).mappings().all()
    ref = rows[drop - 1]["ref"]
    db.execute(delete(setting_changes).where(setting_changes.c.change_id == int(ref.split(":")[1])))
    db.execute(delete(audit_seals))
    seq, previous = 0, ""
    for row in rows:
        if row["ref"] == ref:
            continue
        seq += 1
        previous = link(previous, row["digest"])
        db.execute(insert(audit_seals).values({**row, "seq": seq, "chain": previous}))


def test_each_seal_is_copied_once_and_its_copy_is_read_once(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], bucket: FakeS3
) -> None:
    switch(client, dana, "One", "Two")
    first = chain(client, sam)
    assert (first["intact"], first["anchored"], first["sealed"]) == (True, True, len(bucket.files))
    reads = bucket.reads
    assert chain(client, sam)["anchored"] is True
    # Only the one past the newest is asked for again.
    assert bucket.reads == reads + 1
    with pytest.raises(S3Error):
        S3Anchor("audit", bucket).put(1, {"chain": "0"})


def test_a_chain_rewritten_anywhere_shows_against_its_copies(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], bucket: FakeS3, database_url: str
) -> None:
    switch(client, dana, "One", "Two", "Three", "Four")
    sealed = chain(client, sam)["sealed"]
    engine = make_engine(database_url)
    with engine.begin() as db:
        rewritten(db, drop=sealed - 2)
    engine.dispose()
    # Sealing one more brings the count back to what it was: the newest isn't enough to compare.
    switch(client, dana, "Five")
    found = chain(client, sam)
    assert found["sealed"] == sealed
    assert (found["changed"], found["missing"]) == ([], [])
    assert found["intact"] is False
    assert found["broken_at"] == sealed - 2
    alerts = client.get("/api/engineering/alerts", headers=sam).json()
    assert any("seals were rewritten" in a["text"] for a in alerts)


def test_seals_deleted_from_the_end_show_against_their_copies(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], bucket: FakeS3, database_url: str
) -> None:
    switch(client, dana, "One", "Two")
    sealed = chain(client, sam)["sealed"]
    engine = make_engine(database_url)
    with engine.begin() as db:
        rewritten(db, drop=sealed)
    engine.dispose()
    found = chain(client, sam)
    assert found["intact"] is False
    assert found["broken_at"] == sealed


def test_a_copy_that_failed_is_made_at_the_next_check(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], bucket: FakeS3
) -> None:
    switch(client, dana, "One", "Two", "Three")
    with patch.object(bucket, "put_object", side_effect=S3Error("AccessDenied")) as put:
        refused = chain(client, sam)
    assert (refused["intact"], refused["anchored"]) == (True, False)
    # The rest would be refused too: one try, so the alerts aren't held up.
    assert put.call_count == 1
    assert chain(client, sam)["anchored"] is True


def test_a_copy_another_read_made_first_doesnt_stop_the_rest(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], bucket: FakeS3
) -> None:
    switch(client, dana, "One", "Two", "Three")
    with patch.object(bucket, "put_object", side_effect=S3Error("PreconditionFailed")) as put:
        sealed = chain(client, sam)["sealed"]
    assert put.call_count == sealed


def test_an_entry_sealed_by_another_read_meanwhile_isnt_called_missing(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], bucket: FakeS3, database_url: str
) -> None:
    switch(client, dana, "One")
    chain(client, sam)  # another read seals every entry, the newest included
    engine = make_engine(database_url)
    stale: list[Any] = []
    real = assurance.audit

    def audit_once_stale(db: Connection, limit: int = 100) -> list[Any]:
        # The entries read to compare with were read before that read sealed the newest.
        entries = real(db, limit)
        stale.append(entries)
        return entries[1:] if len(stale) == 1 else entries

    with engine.connect() as db, patch.object(assurance, "audit", audit_once_stale):
        found = assurance.chain_status(db, S3Anchor("audit", bucket))
    engine.dispose()
    assert (found.intact, found.missing, len(stale)) == (True, [], 2)


def test_every_override_of_a_claim_keeps_its_own_sealed_entry(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], database_url: str
) -> None:
    start(client, "CLM-1001")
    decide(client, "CLM-1001", "decline")
    for decision, note in (("refer", "Looking again"), ("decline", "Not covered")):
        body = {"decision": decision, "payout": 0, "reason_code": "evidence", "note": note}
        done = client.post("/api/staff/claims/CLM-1001/override", json=body, headers=dana)
        assert done.status_code == 200, done.text
    entries = client.get("/api/engineering/audit", headers=sam).json()
    mine = {e["ref"]: e["reason"] for e in entries if e["ref"].startswith("override:")}
    assert mine == {
        "override:CLM-1001:1": "evidence: Looking again",
        "override:CLM-1001:2": "evidence: Not covered",
    }
    assert chain(client, sam)["intact"] is True
    engine = make_engine(database_url)
    with engine.begin() as db:
        db.execute(update(claim_overrides).where(claim_overrides.c.nth == 1).values(payout=9))
        changed = {"note": "Something else", "reason_code": "evidence"}
        db.execute(
            update(claim_overrides).where(claim_overrides.c.nth == 1).values(override=changed)
        )
    engine.dispose()
    assert chain(client, sam)["changed"] == ["override:CLM-1001:1"]


def test_a_demo_reset_keeps_the_audit_log(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], bucket: FakeS3
) -> None:
    start(client, "CLM-1001")
    decide(client, "CLM-1001", "decline")
    body = {"decision": "refer", "payout": 0, "reason_code": "evidence", "note": "Looking again"}
    client.post("/api/staff/claims/CLM-1001/override", json=body, headers=dana)
    before = chain(client, sam)["sealed"]
    done = client.post("/api/staff/demo/reset", json={"claims": True}, headers=dana)
    assert done.status_code == 200, done.text
    after = chain(client, sam)
    assert after["sealed"] > before
    assert (after["intact"], after["anchored"]) == (True, True)


def test_a_decision_and_a_payment_are_sealed_and_outlive_a_reset(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], database_url: str
) -> None:
    amount = approve(client, "CLM-1001", "trip_delay", 420, "expense")
    path = "/api/agent/claims/CLM-1001/payment"
    assert (
        client.post(
            path, json={"thread_id": "thread-1", "amount": amount}, headers=AGENT
        ).status_code
        == 200
    )

    def mine() -> list[tuple[str, str]]:
        log = client.get("/api/engineering/audit", headers=sam).json()
        return [(e["ref"], e["change"]) for e in log if e["label"] == "CLM-1001"]

    entries = [
        ("decision:CLM-1001:1", f"approve A${amount:,.2f}"),
        ("payment:CLM-1001:2", f"paid A${amount:,.2f}"),
    ]
    assert sorted(mine()) == entries
    assert chain(client, sam)["intact"] is True
    done = client.post("/api/staff/demo/reset", json={"claims": True}, headers=dana)
    assert done.status_code == 200, done.text
    assert sorted(mine()) == entries
    assert chain(client, sam)["intact"] is True

    engine = make_engine(database_url)
    with engine.begin() as db:
        db.execute(update(claim_records).where(claim_records.c.nth == 2).values(change="paid A$1"))
    engine.dispose()
    assert chain(client, sam)["changed"] == ["payment:CLM-1001:2"]


def test_the_audit_log_never_keeps_personal_data_the_agent_wrote(
    client: TestClient, sam: dict[str, str]
) -> None:
    start(client, "CLM-1001")
    body = {
        "thread_id": "thread-1",
        "decision": "refer",
        "payout": 0,
        "maker": "claim_agent",
        "reason": "r",
    }
    section = "Claims manual 3, call 0412 345 678"
    path = "/api/agent/claims/CLM-1001/decision"
    made = client.post(path, json=body | {"section": section}, headers=AGENT)
    assert made.status_code == 200, made.text
    log = client.get("/api/engineering/audit", headers=sam).json()
    entry = next(e for e in log if e["ref"] == "decision:CLM-1001:1")
    assert entry["reason"].startswith("Claims manual 3")
    assert "345" not in entry["reason"]


def test_a_long_backlog_is_sealed_over_several_reads(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    switch(client, dana, "One", "Two", "Three")
    with patch("undercover_api.audit_chain.MOST_SEALED", 2):
        first, second = chain(client, sam), chain(client, sam)
    assert (first["sealed"], first["intact"]) == (2, True)
    assert (second["sealed"], second["intact"]) == (3, True)


def test_cost_splits_the_spend_by_what_spent_it(
    client: TestClient, sam: dict[str, str], database_url: str
) -> None:
    engine = make_engine(database_url)
    with engine.begin() as db:
        db.execute(
            insert(model_calls).values(
                claim_id="CLM-1001",
                model="claude-haiku-5-5",
                input_tokens=10,
                output_tokens=5,
                cost=0.25,
                created_at=now(),
            )
        )
        db.execute(
            insert(assistant_calls).values(
                agent="wattle", model_calls=2, cost=0.1, created_at=now()
            )
        )
    engine.dispose()
    found = client.get("/api/engineering/costs?days=7", headers=sam).json()
    assert len(found["days"]) == 7
    by = {one["key"]: one["cost"] for one in found["by_source"]}
    assert by["live"] == 0.25
    assert by["wattle"] == 0.1
    assert found["today"] == 0.35
    assert found["dearest"][0]["claim_id"] == "CLM-1001"
    assert client.get("/api/engineering/costs?days=3", headers=sam).status_code == 422


def test_the_activity_feed_shows_who_did_what_and_never_the_claims_words(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], database_url: str
) -> None:
    from undercover_api.db import steps  # noqa: PLC0415 - only this test writes steps

    start(client, "CLM-1001")
    engine = make_engine(database_url)
    with engine.begin() as db:
        for kind, content in [
            ("screening", "No instructions found. The story mentions a SECRET-STORY detail."),
            ("tool_call", 'get_policy {"note": "SECRET-ARGUMENT"}'),
            ("tool_call", 'check_documents {"question": "Is SECRET-QUESTION real?"}'),
            ("tool_call", 'read_section {"section": 6}'),
            ("tool_call", "SECRET-THOUGHT that isn't a tool at all"),
            ("guardian", "Held. The guardian stopped SECRET-GUARDIAN payment."),
            ("error", "The agent stopped: SECRET-ERROR"),
            ("screening", "Instructions found: SECRET-INSTRUCTION in the story."),
        ]:
            db.execute(
                insert(steps).values(
                    claim_id="CLM-1001", kind=kind, content=content, sources=[], created_at=now()
                )
            )
    engine.dispose()
    response = client.get("/api/engineering/activity", headers=sam)
    assert response.status_code == 200
    assert "SECRET" not in response.text
    events = response.json()["events"]
    kinds = {(e["agent"], e["kind"], e["to"], e["tool"]) for e in events}
    assert ("claim_agent", "ask", "documents", "check_documents") in kinds
    assert ("claim_agent", "read", "context", "read_section") in kinds
    assert ("claim_agent", "tool", "api", "get_policy") in kinds
    assert ("screening", "clear", None, "") in kinds
    assert ("screening", "flag", None, "") in kinds
    assert ("guardian", "held", None, "") in kinds
    assert ("claim_agent", "error", None, "") in kinds
    # Words that aren't one of the agent's tools are never shown as written.
    assert ("claim_agent", "tool", "api", "other") in kinds
    # The feed alone, without the team's slower figures.
    assert client.get("/api/engineering/activity?team=false", headers=sam).json()["team"] == []
    team = {p["key"]: p for p in response.json()["team"]}
    assert team["claim_agent"]["working"] is True
    assert len(team) == 9
    # Handlers don't see the console's records.
    assert client.get("/api/engineering/activity", headers=dana).status_code in (401, 403)


def test_polling_the_alerts_reuses_the_last_chain_check(
    client: TestClient, sam: dict[str, str], dana: dict[str, str], database_url: str
) -> None:
    """The bell polls every 30 seconds: the alerts read the whole log once in a while, not on
    every poll, and the Audit page's own check is always fresh and shows on the bell at once."""
    switch(client, dana, "One", "Two")
    reads: list[int] = []
    real = assurance.audit

    def counted(db: Connection, limit: int | None = 100) -> list[Any]:
        if limit is None:
            reads.append(1)
        return real(db, limit)

    with patch.object(assurance, "audit", counted):
        client.get("/api/engineering/alerts", headers=sam)
        client.get("/api/engineering/alerts", headers=sam)
        assert len(reads) == 1  # one read for sealing and checking, none for the second poll
        engine = make_engine(database_url)
        with engine.begin() as db:
            db.execute(
                update(setting_changes).where(setting_changes.c.reason == "One").values(reason="x")
            )
        engine.dispose()
        assert chain(client, sam)["intact"] is False
        alerts = client.get("/api/engineering/alerts", headers=sam).json()
    assert any("changed after it was sealed" in a["text"] for a in alerts)
    with patch.object(assurance, "CHAIN_KEPT_FOR", 0.0):
        later = client.get("/api/engineering/alerts", headers=sam).json()
    assert any("changed after it was sealed" in a["text"] for a in later)
