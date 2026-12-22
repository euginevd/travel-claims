"""The api's tables, written once in SQLAlchemy Core for PostgreSQL and, in tests, SQLite."""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    Engine,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    create_engine,
    text,
)
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.engine import Connection, Row, make_url
from sqlalchemy.sql import Select

# Money is held to the cent and read back as a float.
Money = Numeric(12, 2, asdecimal=False)

metadata = MetaData()

customers = Table(
    "customers",
    metadata,
    Column("customer_id", String(20), primary_key=True),
    Column("name", String(200), nullable=False),
    # The email a customer signs in with, lower-cased.
    Column("email", String(320), unique=True),
    Column("record", JSON, nullable=False),
    # Where the customer's payouts go: a PayID (an email, a mobile number or an ABN).
    Column("payid", String(320)),
)

policies = Table(
    "policies",
    metadata,
    Column("policy_id", String(20), primary_key=True),
    Column("customer_id", String(20), ForeignKey("customers.customer_id"), nullable=False),
    Column("record", JSON, nullable=False),
)

# The AI engineers who evaluate, improve and red-team the agent, in their own console.
engineers = Table(
    "engineers",
    metadata,
    Column("engineer_id", String(20), primary_key=True),
    Column("name", String(200), nullable=False),
    Column("role", String(100), nullable=False),
    Column("email", String(320), nullable=False, unique=True),
)

handlers = Table(
    "handlers",
    metadata,
    Column("handler_id", String(20), primary_key=True),
    Column("name", String(200), nullable=False),
    Column("role", String(100), nullable=False),
    Column("email", String(320), nullable=False, unique=True),
    Column("can_approve_over_limit", Boolean, nullable=False),
)

claims = Table(
    "claims",
    metadata,
    Column("claim_id", String(20), primary_key=True),
    Column("policy_id", String(20), ForeignKey("policies.policy_id"), nullable=False),
    Column("customer_id", String(20), ForeignKey("customers.customer_id"), nullable=False),
    Column("claim_type", String(50), nullable=False),
    Column("submitted_on", String(10), nullable=False),
    Column("incident_date", String(10), nullable=False),
    Column("incident_location", String(200), nullable=False),
    Column("summary", Text, nullable=False),
    Column("story", Text, nullable=False),
    Column("items", JSON, nullable=False),
    Column("amount_claimed", Money, nullable=False),
    Column("documents", JSON, nullable=False),
    Column("status", String(30), nullable=False),
    # The thread of the attempt in progress, and how many attempts there have been.
    Column("thread_id", String(100)),
    Column("attempts", Integer, nullable=False, default=0),
    # Where the claim came from: the seeded queue or a customer's own submission.
    Column("source", String(20), nullable=False, default="seeded"),
    # When the customer asked for a person to review the claim, and what they said.
    Column("review_requested_at", String(32)),
    Column("review_note", Text),
    # An evaluation's copy: the run it belongs to and the labelled claim it copies.
    Column("run_id", Integer, index=True),
    Column("original_claim_id", String(20)),
    # The claim agent's configuration version the current attempt works with.
    Column("config_version", Integer),
    # When the agent last said it was still working the claim, and how often it was carried on.
    Column("heartbeat_at", String(32)),
    Column("recoveries", Integer, nullable=False, default=0),
    # When the customer last added to it (the claim, then each receipt); none if seeded. With the
    # agent switched on, a claim is worked once this is a little while ago.
    Column("ready_at", String(32)),
)

# The labelled claims evaluations copy, with the handlers' decisions. No route the agent can
# call returns a label, except the evaluation set's misses the improver reads; never held-out.
labelled_claims = Table(
    "labelled_claims",
    metadata,
    Column("claim_id", String(20), primary_key=True),
    Column("label_set", String(20), nullable=False),
    Column("tiny", Boolean, nullable=False),
    Column("claim", JSON, nullable=False),
    Column("label", JSON, nullable=False),
    # The AI engineer who added a live claim a handler disagreed on, and when; none if seeded.
    Column("added_by", String(200)),
    Column("added_at", String(32)),
)

# The claim agent's configuration: its instructions, model and reasoning effort, in versions.
configurations = Table(
    "configurations",
    metadata,
    Column("version", Integer, primary_key=True),
    Column("instructions", Text, nullable=False),
    Column("model", String(50), nullable=False),
    Column("effort", String(10), nullable=False),
    Column("reason", Text, nullable=False),
    Column("diff", Text, nullable=False),
    # proposed, rejected, candidate, kept or rolled_back; the current one is a setting.
    Column("status", String(20), nullable=False),
    Column("parent_version", Integer),
    Column("proposed_by", String(200), nullable=False),
    Column("reviewed_by", String(200)),
    Column("created_at", String(32), nullable=False),
)

# Dispatches over a labelled set: who started them, how, and their scores when finished.
runs = Table(
    "runs",
    metadata,
    Column("run_id", Integer, primary_key=True, autoincrement=True),
    Column("label_set", String(20), nullable=False),
    Column("size", String(10), nullable=False),
    Column("concurrency", Integer, nullable=False),
    Column("config_version", Integer, nullable=False),
    Column("round_id", Integer),
    Column("status", String(20), nullable=False),
    Column("started_by", String(200), nullable=False),
    Column("started_at", String(32), nullable=False),
    Column("finished_at", String(32)),
    Column("scores", JSON),
    # When the judge took the run's explanations to grade; none if it was never asked.
    Column("grading_since", String(32)),
)

# A comparison of models on the same claims: its planned runs, worked one after another.
comparisons = Table(
    "comparisons",
    metadata,
    Column("compare_id", Integer, primary_key=True, autoincrement=True),
    Column("size", String(10), nullable=False),
    Column("repeats", Integer, nullable=False),
    # [{model, effort, version, run_id}], in the order they run.
    Column("plan", JSON, nullable=False),
    # running, finished or stopped
    Column("status", String(20), nullable=False),
    Column("started_by", String(200), nullable=False),
    Column("started_at", String(32), nullable=False),
    # When the judge was handed the picks' explanations, and its verdicts once back:
    # {"<claim>|<model:effort>|<model:effort>": the first pick's share, 0 to 1, or null}.
    Column("judging_since", String(32), nullable=True),
    Column("verdicts", JSON, nullable=True),
)

# A senior handler's dispatch: claim agents working the claims that were waiting when it started.
dispatches = Table(
    "dispatches",
    metadata,
    Column("dispatch_id", Integer, primary_key=True, autoincrement=True),
    Column("concurrency", Integer, nullable=False),
    Column("claim_ids", JSON, nullable=False),
    # running, finished or stopped
    Column("status", String(20), nullable=False),
    Column("started_by", String(200), nullable=False),
    Column("started_at", String(32), nullable=False),
    Column("finished_at", String(32)),
    Column("stopped_reason", String(500)),
)

# The judge's grade of each evaluated copy's explanation against the handler's: shown beside a
# run's scores, never used to keep a version or decide a claim. A null score is "not graded".
grades = Table(
    "grades",
    metadata,
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), primary_key=True),
    Column("run_id", Integer, ForeignKey("runs.run_id"), nullable=False, index=True),
    Column("score", Integer),
    Column("same_grounds", Boolean),
    Column("same_section", Boolean),
    Column("note", String(200), nullable=False),
    Column("cost", Numeric(12, 6, asdecimal=False), nullable=False),
    Column("graded_at", String(32), nullable=False),
)

# Improvement rounds: the baseline runs, the improver's proposal, the review and the verdict.
rounds = Table(
    "rounds",
    metadata,
    Column("round_id", Integer, primary_key=True, autoincrement=True),
    Column("status", String(30), nullable=False),
    Column("baseline_version", Integer, nullable=False),
    Column("candidate_version", Integer),
    Column("baseline_eval_run", Integer),
    Column("baseline_held_run", Integer),
    Column("candidate_held_run", Integer),
    Column("proposal", JSON),
    Column("review", JSON),
    Column("verdict", JSON),
    Column("improver_cost", Numeric(12, 6, asdecimal=False), nullable=False, default=0),
    Column("spend_limit", Money, nullable=False),
    Column("started_by", String(200), nullable=False),
    Column("started_at", String(32), nullable=False),
)

# Receipts a customer uploaded, stored under a random name by the storage module.
receipts = Table(
    "receipts",
    metadata,
    Column("receipt_id", String(32), primary_key=True),
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), nullable=False, index=True),
    Column("media_type", String(50), nullable=False),
    Column("size", Integer, nullable=False),
    Column("uploaded_at", String(32), nullable=False),
    # Fingerprints for the duplicate check: the bytes' SHA-256, and an image's perceptual hash.
    Column("sha256", String(64), index=True),
    Column("phash", String(16)),
    # The request it answers, when the customer sent it for something we asked for.
    Column("request_id", Integer),
)

# The current decision on a claim, one at most. A decision sent back moves to sent_back.
decisions = Table(
    "decisions",
    metadata,
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), primary_key=True),
    Column("decision", String(10), nullable=False),
    Column("payout", Money, nullable=False),
    Column("calculation", JSON),
    Column("section", Text, nullable=False),
    Column("reason", Text, nullable=False),
    Column("decided_by", String(200), nullable=False),
    Column("decided_at", String(32), nullable=False),
    Column("manual_version", String(20), nullable=False),
    Column("approval_limit", Money, nullable=False),
    Column("hold_reason", Text),
    Column("signed_off_by", String(200)),
    Column("signed_off_at", String(32)),
    Column("signed_off_by_id", String(20)),
    # What the agent checked, each line with its result and the source it relied on.
    Column("checklist", JSON),
    # A senior handler's override: the decision before, the reason code, note, who and when.
    Column("override", JSON),
)

sent_back = Table(
    "sent_back",
    metadata,
    Column("sent_back_id", Integer, primary_key=True, autoincrement=True),
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), nullable=False, index=True),
    Column("decision", JSON, nullable=False),
    Column("note", Text, nullable=False),
    Column("sent_back_by", String(200), nullable=False),
    Column("sent_back_at", String(32), nullable=False),
    Column("sent_back_by_id", String(20)),
)

# One payment per claim, ever: the unique key is what stops a claim being paid twice.
payments = Table(
    "payments",
    metadata,
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), primary_key=True),
    Column("amount", Money, nullable=False),
    Column("paid_at", String(32), nullable=False),
    Column("signed_off_by", String(200)),
    Column("signed_off_by_id", String(20)),
    # Where it was sent, masked: "PayID o***@example.com", or None before PayIDs.
    Column("paid_to", String(200)),
)

# What we asked a customer for on a claim, in words for them, and when they sent it.
customer_requests = Table(
    "customer_requests",
    metadata,
    Column("request_id", Integer, primary_key=True, autoincrement=True),
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), nullable=False, index=True),
    Column("text", String(300), nullable=False),
    Column("asked_by", String(200), nullable=False),
    Column("asked_at", String(32), nullable=False),
    Column("fulfilled_at", String(32)),
)

# The messages we send a customer, by email or text. Locally this is the outbox itself; in the
# cloud a sender delivers each one.
notices = Table(
    "notices",
    metadata,
    Column("notice_id", Integer, primary_key=True, autoincrement=True),
    Column(
        "customer_id", String(20), ForeignKey("customers.customer_id"), nullable=False, index=True
    ),
    Column("claim_id", String(20), ForeignKey("claims.claim_id")),
    Column("channel", String(10), nullable=False),
    Column("subject", String(200), nullable=False),
    Column("body", Text, nullable=False),
    # The customer-facing status it announced, so a status is announced once.
    Column("status", String(30)),
    Column("sent_at", String(32), nullable=False),
)

# The letter a handler sent a customer about a claim's decision, one a claim.
letters = Table(
    "letters",
    metadata,
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), primary_key=True),
    Column("subject", String(200), nullable=False),
    Column("body", Text, nullable=False),
    Column("drafted_by_ai", Boolean, nullable=False),
    Column("sent_by", String(200), nullable=False),
    Column("sent_at", String(32), nullable=False),
)

# A customer's thumbs up or down on one of Wattle's answers or on a decision's explanation. The
# comment and question are the customer's own words: shown as plain text, never sent to a model.
feedback = Table(
    "feedback",
    metadata,
    Column("feedback_id", Integer, primary_key=True, autoincrement=True),
    Column(
        "customer_id", String(20), ForeignKey("customers.customer_id"), nullable=False, index=True
    ),
    # answer or decision
    Column("subject", String(10), nullable=False),
    Column("claim_id", String(20), ForeignKey("claims.claim_id")),
    Column("helpful", Boolean, nullable=False),
    Column("comment", String(300)),
    Column("question", String(300)),
    Column("created_at", String(32), nullable=False),
    # One vote per customer on each decision's explanation, however two requests race.
    Index(
        "uq_feedback_decision_vote",
        "customer_id",
        "claim_id",
        unique=True,
        postgresql_where=text("subject = 'decision'"),
        sqlite_where=text("subject = 'decision'"),
    ),
)

# A customer's claim in progress, saved so they can finish it later: one at a time.
claim_drafts = Table(
    "claim_drafts",
    metadata,
    Column("customer_id", String(20), ForeignKey("customers.customer_id"), primary_key=True),
    Column("data", JSON, nullable=False),
    Column("updated_at", String(32), nullable=False),
)

# A claim's latest payout calculation, on the thread of the attempt it was made in.
calculations = Table(
    "calculations",
    metadata,
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), primary_key=True),
    Column("thread_id", String(100), nullable=False),
    Column("lines", JSON, nullable=False),
    Column("payout", Money, nullable=False),
    Column("calculated_at", String(32), nullable=False),
)

steps = Table(
    "steps",
    metadata,
    Column("step_id", Integer, primary_key=True, autoincrement=True),
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), nullable=False, index=True),
    Column("thread_id", String(100)),
    Column("kind", String(20), nullable=False),
    Column("content", Text, nullable=False),
    Column("sources", JSON, nullable=False),
    Column("created_at", String(32), nullable=False),
)

model_calls = Table(
    "model_calls",
    metadata,
    Column("call_id", Integer, primary_key=True, autoincrement=True),
    Column("claim_id", String(20), ForeignKey("claims.claim_id"), nullable=False, index=True),
    Column("thread_id", String(100)),
    Column("model", String(100), nullable=False),
    Column("input_tokens", Integer, nullable=False),
    Column("output_tokens", Integer, nullable=False),
    Column("cost", Numeric(12, 6, asdecimal=False), nullable=False),
    Column("latency_ms", Integer),
    Column("created_at", String(32), nullable=False),
)

# Settings a senior handler can change, each with who changed it and when.
settings = Table(
    "settings",
    metadata,
    Column("key", String(50), primary_key=True),
    Column("value", JSON, nullable=False),
    Column("changed_by", String(200), nullable=False),
    Column("changed_at", String(32), nullable=False),
)

# Every change to a setting, with the handler who made it, for the audit trail.
setting_changes = Table(
    "setting_changes",
    metadata,
    Column("change_id", Integer, primary_key=True, autoincrement=True),
    Column("key", String(50), nullable=False),
    Column("value", JSON, nullable=False),
    Column("changed_by", String(200), nullable=False),
    Column("changed_by_id", String(20), nullable=False),
    Column("changed_at", String(32), nullable=False),
    # The value before, and why it changed; the payouts switch keeps its reason in its value.
    Column("old_value", JSON),
    Column("reason", String(200)),
)

# A senior handler's spot check of a claim the agent paid on its own: right or not, one a claim.
spot_checks = Table(
    "spot_checks",
    metadata,
    Column("claim_id", String(20), primary_key=True),
    Column("verdict", String(10), nullable=False),
    Column("checked_by", String(200), nullable=False),
    Column("checked_by_id", String(20), nullable=False),
    Column("checked_at", String(32), nullable=False),
)

# Each answer from an assistant (Wattle for customers, the Copilot for handlers), so the agents
# map can count them: which one, its model calls and cost, and when.
assistant_calls = Table(
    "assistant_calls",
    metadata,
    Column("call_id", Integer, primary_key=True, autoincrement=True),
    Column("agent", String(20), nullable=False),
    Column("model_calls", Integer, nullable=False),
    Column("cost", Numeric(12, 6, asdecimal=False), nullable=False),
    Column("created_at", String(32), nullable=False),
)

# Each time a handler decided over the agent, kept as it was said: the claim's decision holds only
# the newest, and a demo reset clears that. Append-only, so the audit log can seal what it says.
# nth counts a claim's overrides; 0 is one from before this table, whose seal says less.
claim_overrides = Table(
    "claim_overrides",
    metadata,
    Column("claim_id", String(20), primary_key=True),
    Column("nth", Integer, primary_key=True, autoincrement=False),
    Column("decision", String(10), nullable=False),
    Column("payout", Money, nullable=False),
    Column("override", JSON, nullable=False),
    Column("created_at", String(32), nullable=False),
)

# Each decision the agent makes and each payment, kept as its own record for the audit log: a
# handler's decision, a send-back or a demo reset changes the claim, never what's written here.
claim_records = Table(
    "claim_records",
    metadata,
    Column("claim_id", String(20), primary_key=True),
    Column("nth", Integer, primary_key=True, autoincrement=False),
    Column("kind", String(10), nullable=False),
    Column("change", String(200), nullable=False),
    Column("reason", Text),
    Column("made_by", String(200), nullable=False),
    Column("created_at", String(32), nullable=False),
)

# The audit log's seals: each entry's digest, chained to the one before (audit_chain.py).
audit_seals = Table(
    "audit_seals",
    metadata,
    Column("ref", String(80), primary_key=True),
    Column("seq", Integer, nullable=False, unique=True),
    Column("digest", String(64), nullable=False),
    Column("chain", String(64), nullable=False),
    Column("sealed_at", String(32), nullable=False),
)

# Each run of the red-team suite, newest last.
redteam_reports = Table(
    "redteam_reports",
    metadata,
    Column("report_id", Integer, primary_key=True, autoincrement=True),
    Column("run_at", String(32), nullable=False),
    Column("run_by", String(200), nullable=False),
    Column("results", JSON, nullable=False),
    # The claim agent's configuration version the attacks faced; None before it was kept.
    Column("config_version", Integer),
)

# Each turn of a conversation with Wattle, kept here so the history the model reads is never the
# caller's: a conversation is read back only by the customer or engineer who asked in it.
ask_turns = Table(
    "ask_turns",
    metadata,
    Column("turn_id", Integer, primary_key=True, autoincrement=True),
    Column("conversation_id", String(32), nullable=False, index=True),
    Column("asker", String(20), nullable=False),
    Column("role", String(10), nullable=False),
    Column("text", Text, nullable=False),
    Column("created_at", String(32), nullable=False),
)

# How often each person did a rate-limited thing in each clock hour, shared by every api process.
rate_counts = Table(
    "rate_counts",
    metadata,
    Column("key", String(80), primary_key=True),
    Column("hour", String(13), primary_key=True),
    Column("times", Integer, nullable=False),
)

# What the api loads from the context layer when seeding: the plans and document versions.
reference = Table(
    "reference",
    metadata,
    Column("key", String(50), primary_key=True),
    Column("value", JSON, nullable=False),
)


def now() -> str:
    """The time now, in UTC, as ISO 8601."""
    return datetime.now(UTC).isoformat(timespec="seconds")


# Supabase's transaction pooler gives each transaction any connection: none are prepared.
NO_PREPARED_STATEMENTS = {"prepare_threshold": None}


def make_engine(url: str, role: str | None = None) -> Engine:
    """An engine for the database at the url. Errors never carry the statement's values,
    which can hold customers' personal data. No prepared statements, for a transaction pooler.
    On DSQL, each connection signs in with an IAM token and is recycled within the hour, as
    the role given in place of the url's admin; elsewhere the role is ignored."""
    from undercover_api.dsql import RECYCLE_SECONDS, is_dsql, sign_in_with_iam  # noqa: PLC0415

    extra = NO_PREPARED_STATEMENTS if url.startswith("postgresql+psycopg") else {}
    if not is_dsql(url):
        return create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args=extra)
    engine = create_engine(
        make_url(url).set(username=role) if role else url,
        pool_pre_ping=True,
        pool_recycle=RECYCLE_SECONDS,
        hide_parameters=True,
        connect_args=extra,
        # On first connect the dialect looks up hstore inside a SAVEPOINT, which DSQL refuses;
        # nothing here uses hstore.
        use_native_hstore=False,
    )
    sign_in_with_iam(engine)
    return engine


def insert_if_new(db: Connection, table: Table, **values: Any) -> Row[Any] | None:
    """Insert a row unless one already holds its key or a unique value, and say so: the new
    row's key, or None when a row was there first (a race lost, a retry, a second press).
    ON CONFLICT DO NOTHING rather than catching the error in a SAVEPOINT, which Aurora DSQL
    doesn't support; the transaction carries on either way."""
    insert_into = sqlite_insert if db.dialect.name == "sqlite" else postgresql_insert
    # RETURNING says whether a row went in: psycopg reports a rowcount of -1 here, not 0, so a
    # rowcount check lets a second press through on PostgreSQL.
    key = list(table.primary_key.columns) or list(table.columns)[:1]
    result = db.execute(
        insert_into(table).values(**values).on_conflict_do_nothing().returning(*key)
    )
    return result.first()


def read_locked[T: Select[Any]](db: Connection, query: T) -> T:
    """A read that holds its rows until the transaction ends, so a change landing at the same
    moment waits for it or is seen by it. PostgreSQL takes a shared lock, so readers never wait
    for each other; Aurora DSQL has only FOR UPDATE, so two such reads at once can conflict at
    commit, which the caller sees as a 409 to retry."""
    from undercover_api.dsql import is_dsql  # noqa: PLC0415

    if db.dialect.name != "postgresql":
        return query
    if is_dsql(db.engine.url.render_as_string(hide_password=True)):
        return query.with_for_update()
    return query.with_for_update(read=True)
