"""Wattle's conversations, kept by the api: the history the model reads comes from here, never
from the caller, and a conversation is read back only by the person who asked in it."""

import uuid
from dataclasses import dataclass

from sqlalchemy import Connection, insert, select

from undercover_api.db import ask_turns, now

# The turns the model reads, newest last: four questions and their answers.
TURNS_READ = 8
TURN_LENGTH = 2000


@dataclass(frozen=True)
class Conversation:
    conversation_id: str
    history: list[dict[str, str]]


def conversation_of(db: Connection, asker: str, conversation_id: str) -> Conversation:
    """The asker's conversation with its latest turns, or a new one when the id is none of
    theirs (none given, someone else's, or cleared by a reset)."""
    if not conversation_id:
        return Conversation(uuid.uuid4().hex, [])
    rows = db.execute(
        select(ask_turns.c.role, ask_turns.c.text)
        .where(ask_turns.c.conversation_id == conversation_id, ask_turns.c.asker == asker)
        .order_by(ask_turns.c.turn_id.desc())
        .limit(TURNS_READ)
    ).all()
    if not rows:
        return Conversation(uuid.uuid4().hex, [])
    return Conversation(conversation_id, [{"role": r, "text": t} for r, t in reversed(rows)])


def keep_turn(
    db: Connection, asker: str, conversation: Conversation, question: str, answer: str
) -> None:
    """Add a question and its answer to the conversation."""
    stamp = now()
    db.execute(
        insert(ask_turns),
        [
            {
                "conversation_id": conversation.conversation_id,
                "asker": asker,
                "role": role,
                "text": text[:TURN_LENGTH],
                "created_at": stamp,
            }
            for role, text in (("user", question), ("assistant", answer))
        ],
    )
