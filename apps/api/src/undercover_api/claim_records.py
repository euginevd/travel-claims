"""What the agent decided and what was paid, written once for the audit log to seal.

Live claims only: an evaluation's copies and the red team's claims are in their own reports."""

from typing import Literal

from fastapi import HTTPException
from sqlalchemy import Connection, RowMapping, func, select

from undercover_api.db import claim_records, insert_if_new, now
from undercover_api.evaluations import EVALUATION
from undercover_api.redteam import REDTEAM_CUSTOMER


def record(  # noqa: PLR0913 - one action, said in full
    db: Connection,
    claim: RowMapping,
    kind: Literal["decision", "payment"],
    *,
    change: str,
    by: str,
    reason: str | None = None,
) -> None:
    """Keep one action on a claim, in the same transaction as the action itself."""
    if claim["source"] == EVALUATION or claim["customer_id"] == REDTEAM_CUSTOMER:
        return
    claim_id = claim["claim_id"]
    before = db.execute(
        select(func.max(claim_records.c.nth)).where(claim_records.c.claim_id == claim_id)
    ).scalar_one()
    if not insert_if_new(
        db,
        claim_records,
        claim_id=claim_id,
        nth=(before or 0) + 1,
        kind=kind,
        change=change,
        reason=reason,
        made_by=by,
        created_at=now(),
    ):
        raise HTTPException(409, f"Claim {claim_id} changed; reload and try again")
