"""Overrides made before each had its own record are copied across, and a seal made then holds."""

from alembic import command
from sqlalchemy import insert, select

from undercover_api.assurance import audit, chain_status
from undercover_api.db import audit_seals, claim_overrides, decisions, make_engine
from undercover_api.migrate import alembic_config, upgrade

OVERRIDE = {
    "reason_code": "evidence",
    "note": "Receipt ok",
    "by": "Dana Whitfield",
    "by_id": "HND-1",
    "at": "2026-11-14T09:00:00+00:00",
    "previous_decision": "decline",
    "previous_payout": 0,
}


def test_an_override_from_before_keeps_its_place_in_the_log(database_url: str) -> None:
    command.downgrade(alembic_config(database_url), "0021")
    engine = make_engine(database_url)
    with engine.begin() as db:
        db.execute(
            insert(decisions).values(
                claim_id="CLM-1001",
                decision="approve",
                payout=150,
                section="6",
                reason="Covered",
                decided_by="Dana Whitfield",
                decided_at=OVERRIDE["at"],
                manual_version="1",
                approval_limit=1000,
                override=OVERRIDE,
            )
        )
        # As the old code sealed it: by claim, and only that the entry exists.
        db.execute(
            insert(audit_seals).values(
                ref="override:CLM-1001",
                seq=1,
                digest="d",
                chain="c",
                sealed_at=OVERRIDE["at"],
            )
        )
    upgrade(database_url)
    with engine.connect() as db:
        assert db.execute(select(claim_overrides.c.nth)).scalars().all() == [0]
        (entry,) = [e for e in audit(db) if e.kind == "decision"]
        assert (entry.ref, entry.before) == ("override:CLM-1001", "decline")
        assert entry.reason == "evidence: Receipt ok"
        assert "override:CLM-1001" not in chain_status(db).missing
    engine.dispose()
