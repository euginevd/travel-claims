"""Rate limits, counted in the database so every api process shares one count: how many times
each person did a thing in this clock hour, against what an hour allows."""

import logging
from dataclasses import dataclass
from datetime import UTC, datetime

from fastapi import HTTPException
from sqlalchemy import Connection, delete
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from undercover_api.db import rate_counts

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Limit:
    """A thing a person may do so many times an hour, and what they're told past that."""

    kind: str
    per_hour: int
    refusal: str


DRAFTS = Limit("draft", 10, "That's a lot of drafts in an hour. Please try again later.")
QUESTIONS = Limit("ask", 20, "That's a lot of questions in an hour. Please try again later.")
FEEDBACK = Limit("feedback", 30, "That's a lot of feedback in an hour. Please try again later.")
NEW_CLAIMS = Limit("claim", 20, "That's a lot of new claims in an hour. Please try again later.")
# Work this claim and Retry share one count: each hands a claim to the agent.
WORK = Limit("work", 120, "That's a lot of claims handed to the agent in an hour; try again soon.")
LETTERS = Limit(
    "letter", 60, "That's a lot of letters drafted in an hour; write this one yourself."
)


def refuse_past(db: Connection, limit: Limit, who: str) -> None:
    """Count one more for this person this hour, or refuse with a 429 past the limit. The count
    is committed at once: it stands if the work then fails, and holds its row only briefly."""
    key = f"{limit.kind}:{who}"
    hour = datetime.now(UTC).strftime("%Y-%m-%dT%H")
    db.execute(delete(rate_counts).where(rate_counts.c.key == key, rate_counts.c.hour < hour))
    insert_into = sqlite_insert if db.dialect.name == "sqlite" else postgresql_insert
    added = insert_into(rate_counts).values(key=key, hour=hour, times=1)
    times = db.execute(
        added.on_conflict_do_update(
            index_elements=[rate_counts.c.key, rate_counts.c.hour],
            set_={"times": rate_counts.c.times + 1},
        ).returning(rate_counts.c.times)
    ).scalar_one()
    db.commit()
    if times > limit.per_hour:
        log.info("rate limit reached: %s", limit.kind)
        raise HTTPException(429, limit.refusal)
