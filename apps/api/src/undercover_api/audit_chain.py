"""The audit log made tamper-evident: each entry is sealed once with a SHA-256 digest of what it
says, chained to the seal before it, in an append-only table.

Editing or deleting a sealed record afterwards (a switch's reason, an override, who added a
claim to the evaluation set) changes its digest or leaves its seal with nothing to match, and
re-sealing can't hide it: every seal after it carries the old chain. The control plane checks
the chain and raises an alert if it's broken.

Entries are sealed when the Audit page checks the chain or the alerts do (at most every five
minutes, decision 102), so a record changed before its first seal isn't caught. The seals are
only as safe as the database role that could rewrite them, so on AWS each one is also copied,
once, to storage that refuses an overwrite, and every check compares every seal with its copy
(decision 89)."""

import hashlib
import json
import logging
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, Any, Protocol

from pydantic import BaseModel
from sqlalchemy import Connection, func, select

from undercover_api.db import audit_seals, insert_if_new, now

if TYPE_CHECKING:
    from undercover_api.assurance import AuditEntry

# How many copies are read at once, the first time a process checks them.
READERS = 16
# The most sealed in one read, well under the 3,000 rows one Aurora DSQL transaction can change;
# the next read carries on from there.
MOST_SEALED = 1000
# S3's answers when another read made the copy first, or is making it now.
COPIED_ALREADY = {"PreconditionFailed", "ConditionalRequestConflict"}


def may_change(entry: AuditEntry) -> bool:
    """Whether an entry's record may rightly change later, so its seal covers only that it
    exists, not what it says: a version, whose status and reviewer move on, and an override from
    before each one had its own record (its ref has no number)."""
    return entry.kind == "version" or (entry.kind == "decision" and entry.ref.count(":") == 1)


log = logging.getLogger(__name__)


class Anchor(Protocol):
    """Write-once storage for the seals: `put` raises when there's a copy already, and `chains`
    leaves out a seal whose copy is missing or can't be read."""

    def put(self, seq: int, record: dict[str, Any]) -> None: ...
    def chains(self, seqs: Iterable[int]) -> dict[int, str]: ...


class S3Anchor:
    """Seals in an S3 bucket. If-None-Match writes each copy once, the bucket's policy refuses a
    write without it and any delete but the pipeline's, and Object Lock keeps every version
    (governance mode, so a teardown can still empty it). A copy never changes, so each process
    reads it once."""

    def __init__(self, bucket: str, client: Any) -> None:
        self._bucket = bucket
        self._s3 = client
        self._read: dict[int, str] = {}

    def put(self, seq: int, record: dict[str, Any]) -> None:
        self._s3.put_object(
            Bucket=self._bucket,
            Key=f"seals/{seq:08d}.json",
            Body=json.dumps(record).encode(),
            ContentType="application/json",
            IfNoneMatch="*",
        )

    def chains(self, seqs: Iterable[int]) -> dict[int, str]:
        wanted = list(seqs)
        unread = [seq for seq in wanted if seq not in self._read]
        if unread:
            with ThreadPoolExecutor(min(READERS, len(unread))) as readers:
                for seq, chain in zip(unread, readers.map(self._chain_at, unread), strict=True):
                    if chain is not None:
                        self._read[seq] = chain
        return {seq: self._read[seq] for seq in wanted if seq in self._read}

    def _chain_at(self, seq: int) -> str | None:
        try:
            found = self._s3.get_object(Bucket=self._bucket, Key=f"seals/{seq:08d}.json")
        except Exception:  # noqa: BLE001 - missing or unreadable: no copy to compare
            return None
        return str(json.loads(found["Body"].read())["chain"])


class ChainStatus(BaseModel):
    sealed: int
    intact: bool
    anchored: bool = False
    changed: list[str]
    missing: list[str]
    broken_at: int | None


def digest_of(entry: AuditEntry) -> str:
    """A SHA-256 of what the entry says, in a fixed order."""
    fields = {"ref": entry.ref, "at": entry.at, "kind": entry.kind, "label": entry.label}
    if not may_change(entry):
        fields |= {
            "change": entry.change,
            "before": entry.before,
            "reason": entry.reason,
            "by": entry.by,
        }
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def link(previous: str, digest: str) -> str:
    return hashlib.sha256(f"{previous}{digest}".encode()).hexdigest()


def seal(db: Connection, entries: list[AuditEntry]) -> None:
    """Seal every entry not yet sealed, oldest first, each chained to the last seal."""
    sealed = set(db.execute(select(audit_seals.c.ref)).scalars())
    last = db.execute(
        select(audit_seals.c.seq, audit_seals.c.chain).order_by(audit_seals.c.seq.desc()).limit(1)
    ).first()
    seq, chain = (int(last[0]), str(last[1])) if last else (0, "")
    new = [entry for entry in sorted(entries, key=lambda e: e.at) if entry.ref not in sealed]
    for entry in new[:MOST_SEALED]:
        digest = digest_of(entry)
        seq += 1
        chain = link(chain, digest)
        record = {
            "ref": entry.ref,
            "seq": seq,
            "digest": digest,
            "chain": chain,
            "sealed_at": now(),
        }
        if insert_if_new(db, audit_seals, **record) is None:
            # Another read sealed at this place first: stop, and the next read carries on from
            # the chain as stored, never from one this loop made up.
            return


def code_of(error: Exception) -> str:
    """S3's own name for what went wrong, or the error's kind when S3 never answered."""
    response: dict[str, Any] = getattr(error, "response", None) or {}
    return str(response.get("Error", {}).get("Code") or type(error).__name__)


def copy_seals(db: Connection, anchor: Anchor) -> dict[int, str]:
    """Copy every seal that has no copy yet, and return the chain each copy holds. Only
    committed seals are copied: a copy is written once, so one for a seal that was then rolled
    back would contradict the seal that took its place."""
    db.commit()
    rows = db.execute(select(audit_seals).order_by(audit_seals.c.seq)).mappings().all()
    copies = anchor.chains(int(row["seq"]) for row in rows)
    uncopied = [row for row in rows if int(row["seq"]) not in copies]
    for row in uncopied:
        try:
            anchor.put(int(row["seq"]), dict(row))
        except Exception as error:  # noqa: BLE001 - whatever storage says, the alerts must still load
            code = code_of(error)
            if code in COPIED_ALREADY:
                continue
            # The rest would fail the same way, and each try holds up the alerts: the next check
            # carries on from here.
            log.warning("audit seal %s wasn't copied to write-once storage: %s", row["seq"], code)
            break
    return copies | anchor.chains(int(row["seq"]) for row in uncopied)


def cut_short(db: Connection, anchor: Anchor, count: int) -> bool:
    """Whether a copy is there for a seal past the newest, so the last seals were deleted. Read
    again before saying so: another read may have just sealed and copied it."""
    if not anchor.chains([count + 1]):
        return False
    db.commit()
    newest = db.execute(select(func.max(audit_seals.c.seq))).scalar_one()
    return int(newest or 0) <= count


def verify(
    db: Connection,
    read: Callable[[], list[AuditEntry]],
    anchor: Anchor | None = None,
    entries: list[AuditEntry] | None = None,
) -> ChainStatus:
    """Recompute the chain and each sealed entry's digest against the records as they are now,
    and compare every seal with its write-once copy when there is one. `entries` are the records
    the caller has just read (read here when not given), and they're read again before one is
    called missing: another read may have just sealed it."""
    copies = copy_seals(db, anchor) if anchor is not None else {}
    current = {entry.ref: digest_of(entry) for entry in (read() if entries is None else entries)}
    changed: list[str] = []
    missing: list[str] = []
    broken_at: int | None = None
    count = copied = 0
    chain = ""
    for ref, seq, digest, stored in db.execute(
        select(
            audit_seals.c.ref, audit_seals.c.seq, audit_seals.c.digest, audit_seals.c.chain
        ).order_by(audit_seals.c.seq)
    ):
        chain = link(chain, str(digest))
        count = int(seq)
        copied += count in copies
        if broken_at is None and (chain != stored or copies.get(count, chain) != chain):
            broken_at = count
        if ref not in current:
            missing.append(str(ref))
        elif current[ref] != digest:
            changed.append(str(ref))
    if missing:
        db.commit()
        there = {entry.ref for entry in read()}
        missing = [ref for ref in missing if ref not in there]
    if anchor is not None and broken_at is None and cut_short(db, anchor, count):
        broken_at = count + 1
    return ChainStatus(
        sealed=count,
        intact=not changed and not missing and broken_at is None,
        anchored=anchor is not None and 0 < count == copied,
        changed=changed,
        missing=missing,
        broken_at=broken_at,
    )
