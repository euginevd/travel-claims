"""The settings a senior handler changes on the dashboard's Settings page: the approval limit,
a round's spending limit, the agent's two objectives and how many claim agents work at once.

Every handler reads them, and the AI engineers read them in the console; only a handler who can
sign off over the approval limit changes them, within fixed ranges, and each changed value is
kept in the audit history with who, when, the value before and the reason.

The approval limit takes two people (decision 75): any handler proposes a new one, which changes
nothing, and a senior handler who didn't propose it approves it. Both are in the
audit history.

A new approval limit applies to decisions made after it. Each decision records the limit it was
made under, a payout held for sign-off stays held whatever the limit becomes, and nothing
already paid is touched (payments.py).
"""

import logging
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy import Connection, delete, insert, select, update

from undercover_api.auth import Database, SeniorHandler, SignedIn, SignedInEngineer
from undercover_api.claims import APPROVAL_LIMIT, approval_limit
from undercover_api.db import insert_if_new, now, setting_changes, settings
from undercover_api.improvement import SPEND_LIMIT, spend_limit
from undercover_api.models import Handler, Strict

log = logging.getLogger(__name__)

ACCURACY_OBJECTIVE = "accuracy_objective"
STRAIGHT_THROUGH_OBJECTIVE = "straight_through_objective"
AGENTS_AT_ONCE = "agents_at_once"
# The new limit waiting for a senior handler, if there is one: the setting itself is untouched.
PROPOSED_LIMIT = "approval_limit_proposed"
DECLINED_LIMIT = "approval_limit_declined"
DEFAULTS: dict[str, float] = {
    ACCURACY_OBJECTIVE: 0.8,
    STRAIGHT_THROUGH_OBJECTIVE: 0.7,
    AGENTS_AT_ONCE: 5,
}
# The lowest and highest value each setting takes; the pages show the same ranges.
RANGES: dict[str, tuple[float, float]] = {
    APPROVAL_LIMIT: (100, 5000),
    SPEND_LIMIT: (0.5, 10),
    ACCURACY_OBJECTIVE: (0.5, 1),
    STRAIGHT_THROUGH_OBJECTIVE: (0, 1),
    AGENTS_AT_ONCE: (1, 25),
}
# Money is kept to the cent and a share to a hundredth of a percent.
DECIMALS = {APPROVAL_LIMIT: 2, SPEND_LIMIT: 2, ACCURACY_OBJECTIVE: 4, STRAIGHT_THROUGH_OBJECTIVE: 4}
RECENT_CHANGES = 10

staff_settings_router = APIRouter(prefix="/api/staff/settings")
engineer_settings_router = APIRouter(prefix="/api/engineering/settings")


Reason = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] | None


def within(key: str, *, whole: bool = False) -> Any:
    """A request field, optional, held to its setting's range; a whole number takes no float."""
    low, high = RANGES[key]
    if whole:
        return Field(default=None, ge=low, le=high, strict=True)
    return Field(default=None, ge=low, le=high, allow_inf_nan=False)


class SettingValues(BaseModel):
    approval_limit: float = Field(
        description="Australian dollars; a payout over it needs a sign-off"
    )
    round_spend_limit: float = Field(
        description="Australian dollars an improvement round may spend"
    )
    accuracy_objective: float = Field(description="The held-out accuracy the agent must meet")
    straight_through_objective: float = Field(description="The share decided without a referral")
    agents_at_once: int = Field(description="The number the dispatch and run forms start with")


class SettingsRequest(Strict):
    """The values to change; one left out stays as it is. The approval limit isn't one of them: a
    new one is proposed, then approved by someone else."""

    round_spend_limit: float | None = within(SPEND_LIMIT)
    accuracy_objective: float | None = within(ACCURACY_OBJECTIVE)
    straight_through_objective: float | None = within(STRAIGHT_THROUGH_OBJECTIVE)
    agents_at_once: int | None = within(AGENTS_AT_ONCE, whole=True)
    reason: Reason = None


class LimitProposal(Strict):
    value: float = Field(
        ge=RANGES[APPROVAL_LIMIT][0], le=RANGES[APPROVAL_LIMIT][1], allow_inf_nan=False
    )
    reason: Reason = None


class LimitDecision(Strict):
    """The value the senior handler was shown, so they never approve one they didn't see."""

    value: float


class PendingLimit(BaseModel):
    value: float
    proposed_by: str
    proposed_by_id: str
    proposed_at: str
    reason: str | None


class Range(BaseModel):
    min: float
    max: float


class SettingChange(BaseModel):
    key: str
    old: float | None
    new: float
    changed_by: str
    changed_at: str
    reason: str | None


class SettingsView(BaseModel):
    values: SettingValues
    ranges: dict[str, Range]
    changes: list[SettingChange]
    pending_limit: PendingLimit | None = Field(
        default=None, description="A proposed approval limit, not in force"
    )


def stored(db: Connection, key: str) -> float:
    """A setting kept only here: its stored value, or its default when never changed."""
    value = db.execute(select(settings.c.value).where(settings.c.key == key)).scalar_one_or_none()
    return float(value) if value is not None else DEFAULTS[key]


def accuracy_objective(db: Connection) -> float:
    return stored(db, ACCURACY_OBJECTIVE)


def straight_through_objective(db: Connection) -> float:
    return stored(db, STRAIGHT_THROUGH_OBJECTIVE)


def setting_values(db: Connection) -> SettingValues:
    """The values in force, each read the way the code that enforces it reads it."""
    return SettingValues(
        approval_limit=approval_limit(db),
        round_spend_limit=spend_limit(db),
        accuracy_objective=accuracy_objective(db),
        straight_through_objective=straight_through_objective(db),
        agents_at_once=int(stored(db, AGENTS_AT_ONCE)),
    )


def recent_changes(db: Connection) -> list[SettingChange]:
    """The latest changes to these settings, newest first; never the payouts switch's."""
    rows = db.execute(
        select(setting_changes)
        .where(setting_changes.c.key.in_(RANGES))
        .order_by(setting_changes.c.change_id.desc())
        .limit(RECENT_CHANGES)
    ).mappings()
    return [
        SettingChange(
            key=row["key"],
            old=row["old_value"],
            new=row["value"],
            changed_by=row["changed_by"],
            changed_at=row["changed_at"],
            reason=row["reason"],
        )
        for row in rows
    ]


def pending_limit(db: Connection, *, lock: bool = False) -> PendingLimit | None:
    """The proposed approval limit waiting for a senior handler, if there is one."""
    query = select(settings.c.value).where(settings.c.key == PROPOSED_LIMIT)
    value = db.execute(query.with_for_update() if lock else query).scalar_one_or_none()
    return PendingLimit.model_validate(value) if value else None


def record_limit(
    db: Connection, key: str, new: float, handler: Handler, reason: str | None
) -> None:
    """One audit row for a step in changing the limit, beside the limit in force before it."""
    db.execute(
        insert(setting_changes).values(
            key=key,
            value=new,
            old_value=approval_limit(db),
            reason=reason,
            changed_by=handler.name,
            changed_by_id=handler.handler_id,
            changed_at=now(),
        )
    )


def propose_limit(db: Connection, proposal: LimitProposal, handler: Handler) -> None:
    """Put a new limit forward. The one in force stays until somebody else approves this one."""
    value = round(proposal.value, 2)
    if value == approval_limit(db):
        raise HTTPException(409, "That's the approval limit already in force")
    pending = PendingLimit(
        value=value,
        proposed_by=handler.name,
        proposed_by_id=handler.handler_id,
        proposed_at=now(),
        reason=proposal.reason or None,
    )
    row = {
        "key": PROPOSED_LIMIT,
        "value": pending.model_dump(),
        "changed_by": handler.name,
        "changed_at": pending.proposed_at,
    }
    if not insert_if_new(db, settings, **row):
        raise HTTPException(409, "A new approval limit is already waiting for a senior handler")
    record_limit(db, PROPOSED_LIMIT, value, handler, pending.reason)


def decide_limit(
    db: Connection, decision: LimitDecision, handler: Handler, *, approve: bool
) -> None:
    """Approve the proposed limit, as a senior handler who didn't propose it, or decline it, which
    changes nothing and so may be the proposer's own change of mind."""
    pending = pending_limit(db, lock=True)
    if pending is None or pending.value != round(decision.value, 2):
        raise HTTPException(409, "That proposal isn't waiting any more; look again")
    if approve and pending.proposed_by_id == handler.handler_id:
        raise HTTPException(403, "You proposed this limit, so someone else has to approve it")
    db.execute(delete(settings).where(settings.c.key == PROPOSED_LIMIT))
    said = f"Proposed by {pending.proposed_by}" + (f": {pending.reason}" if pending.reason else "")
    if not approve:
        record_limit(db, DECLINED_LIMIT, pending.value, handler, said)
        return
    # Before the change, so the row keeps the limit it replaces.
    record_limit(db, APPROVAL_LIMIT, pending.value, handler, said)
    values = {"value": pending.value, "changed_by": handler.name, "changed_at": now()}
    found = db.execute(update(settings).where(settings.c.key == APPROVAL_LIMIT).values(**values))
    if not found.rowcount:
        db.execute(insert(settings).values(key=APPROVAL_LIMIT, **values))


def settings_view(db: Connection) -> SettingsView:
    return SettingsView(
        values=setting_values(db),
        ranges={key: Range(min=low, max=high) for key, (low, high) in RANGES.items()},
        changes=recent_changes(db),
        pending_limit=pending_limit(db),
    )


def change_settings(db: Connection, request: SettingsRequest, handler: Handler) -> list[str]:
    """Put the request's new values in place, one audit row per value that changed. Says which
    keys changed."""
    wanted = request.model_dump(exclude={"reason"}, exclude_none=True)
    # Hold the rows being changed, so two saves at once can't each record a stale value before.
    db.execute(select(settings.c.key).where(settings.c.key.in_(wanted)).with_for_update()).all()
    current = setting_values(db).model_dump()
    stamp = now()
    changed: list[str] = []
    for key, value in wanted.items():
        new = round(value, DECIMALS[key]) if key in DECIMALS else value
        if new == current[key]:
            continue
        values = {"value": new, "changed_by": handler.name, "changed_at": stamp}
        if not db.execute(update(settings).where(settings.c.key == key).values(**values)).rowcount:
            db.execute(insert(settings).values(key=key, **values))
        db.execute(
            insert(setting_changes).values(
                key=key,
                value=new,
                old_value=current[key],
                reason=request.reason or None,
                changed_by=handler.name,
                changed_by_id=handler.handler_id,
                changed_at=stamp,
            )
        )
        changed.append(key)
    return changed


@staff_settings_router.get("", operation_id="get_settings")
def get_settings_for_staff(_: SignedIn, db: Database) -> SettingsView:
    """The settings in force, their ranges and the latest changes."""
    return settings_view(db)


@staff_settings_router.put("", operation_id="change_settings")
def put_settings(request: SettingsRequest, handler: SeniorHandler, db: Database) -> SettingsView:
    """Change settings as the senior handler signed in; never the approval limit."""
    changed = change_settings(db, request, handler)
    if changed:
        log.warning("settings %s changed by handler %s", ", ".join(changed), handler.handler_id)
    return settings_view(db)


@staff_settings_router.post("/approval-limit", operation_id="propose_approval_limit")
def post_limit(proposal: LimitProposal, handler: SignedIn, db: Database) -> SettingsView:
    """Propose a new approval limit, as any handler. Nothing changes until someone else approves."""
    propose_limit(db, proposal, handler)
    log.warning("approval limit proposed by handler %s", handler.handler_id)
    return settings_view(db)


@staff_settings_router.post("/approval-limit/approve", operation_id="approve_approval_limit")
def approve_limit(decision: LimitDecision, handler: SeniorHandler, db: Database) -> SettingsView:
    """Approve the proposed limit, as a senior handler who didn't propose it. It applies to
    decisions made from now on: nothing held is released and nothing paid is touched."""
    decide_limit(db, decision, handler, approve=True)
    log.warning("approval limit approved by handler %s", handler.handler_id)
    return settings_view(db)


@staff_settings_router.post("/approval-limit/decline", operation_id="decline_approval_limit")
def decline_limit(decision: LimitDecision, handler: SeniorHandler, db: Database) -> SettingsView:
    """Turn the proposed limit down; the one in force stays."""
    decide_limit(db, decision, handler, approve=False)
    log.warning("approval limit declined by handler %s", handler.handler_id)
    return settings_view(db)


@engineer_settings_router.get("", operation_id="get_settings_for_engineers")
def get_settings_for_engineers(_: SignedInEngineer, db: Database) -> SettingsView:
    """The settings in force, read-only, for the AI engineers' console."""
    return settings_view(db)
