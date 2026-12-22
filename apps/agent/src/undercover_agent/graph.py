# pyright: reportUnknownMemberType=false, reportUnknownArgumentType=false, reportUnknownLambdaType=false, reportMissingTypeStubs=false
# LangGraph is only partly typed; strict checks on its members are switched off in this file.
"""The claim graph: the hidden-instruction check first, then the claim agent's turns and tools
until it records a decision, then code pays it or waits for a handler's sign-off.

Its progress is saved after every step on the claim's thread, so a stopped claim carries on
from where it got to, and a held payout waits with interrupt() until the api resumes it.
"""

import operator
import re
from importlib.resources import files  # nosemgrep: python37-compatibility-importlib2 - Python 3.14
from typing import Annotated, Any, Literal, NotRequired, TypedDict, cast

from anthropic.types import Message
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import interrupt

from undercover_agent.api_client import ApiClient, ApiError
from undercover_agent.memory import Memory, memory_of, uses_memory
from undercover_agent.models import Call, Claude, SpecialistKind
from undercover_agent.programs import PROGRAM_TOOL, ProgramRunner
from undercover_agent.receipts import ReceiptReader
from undercover_agent.tools import (
    TOOLS,
    Context,
    Result,
    as_text,
    claim_as_read,
    receipt_content,
    run_tool,
    with_receipts,
)

Json = dict[str, Any]
# The api answers a payment with this while payouts are paused.
PAUSED = 423
NOT_FOUND = 404
# A remembered line starts with its claim's id (memory_of).
REMEMBERED_CLAIM = re.compile(r"CLM-\d+")
INSTRUCTIONS = files("undercover_agent").joinpath("instructions.md").read_text(encoding="utf-8")
SCREEN_SECTION = "Claims manual: referral when a claim needs a person's judgement"

Outcome = Literal["", "referred", "approved", "held", "decided", "signed_off", "stopped"]


class ClaimState(TypedDict):
    """What the graph keeps for one claim, saved after every step."""

    messages: Annotated[list[Json], operator.add]
    model_calls: Annotated[int, operator.add]
    outcome: Outcome
    payout: float
    # The attempt's configuration: instructions, model and effort, read once at the start.
    configuration: Json
    # The receipts the hidden-instruction check has read: only these reach a specialist.
    screened: NotRequired[list[str]]


def ids(config: RunnableConfig) -> tuple[str, str]:
    """The claim and thread the graph is working, from its config, never from the model."""
    configurable = config.get("configurable") or {}
    return str(configurable["claim_id"]), str(configurable["thread_id"])


def build_graph(  # noqa: C901, PLR0913, PLR0915 - the nodes are closures over their dependencies
    api: ApiClient,
    claude: Claude,
    context: Context,
    checkpointer: BaseCheckpointSaver[Any],
    *,
    max_model_calls: int,
    memory: Memory | None = None,
    programs: ProgramRunner | None = None,
    receipts: ReceiptReader | None = None,
) -> CompiledStateGraph[ClaimState, None, ClaimState, ClaimState]:
    """The claim graph, wired to the api, Claude, the context layer, a checkpointer and,
    when there are, the memory of each customer, a sandbox for lookup programs and a reader
    that turns receipts into fields before any model sees them."""
    tools = [*TOOLS, PROGRAM_TOOL] if programs else TOOLS

    def exists(line: str) -> bool:
        """Whether a remembered claim still exists: a demo reset removes claims, and memory of
        one that's gone would make a fresh claim look like a repeat."""
        named = REMEMBERED_CLAIM.match(line)
        if named is None:
            return True
        try:
            api.claim(named.group(0))
        except ApiError as error:
            return error.status != NOT_FOUND
        return True

    def recall(claim_id: str) -> str:
        claim = api.claim(claim_id)
        if memory is None or not uses_memory(claim):
            return "Memory isn't used for this claim."
        found = [
            line for line in memory.recall(str(claim["customer_id"]), claim_id) if exists(line)
        ]
        if not found:
            return "Nothing remembered about this customer yet."
        return "Remembered about this customer:\n" + "\n".join(f"- {line}" for line in found)

    def remember(claim: Json) -> None:
        if memory is None or not uses_memory(claim) or not claim.get("decision"):
            return
        memory.remember(str(claim["customer_id"]), str(claim["claim_id"]), memory_of(claim))

    def record_call(claim_id: str, thread_id: str, call: Call) -> None:
        api.record_model_call(claim_id, thread_id, call)

    def refer(  # noqa: PLR0913, PLR0917 - a referral's parts
        claim_id: str,
        thread_id: str,
        reason: str,
        maker: str,
        section: str,
        checklist: list[Json] | None = None,
    ) -> Json:
        request = {
            "decision": "refer",
            "payout": 0,
            "section": section,
            "reason": reason,
            "maker": maker,
            "checklist": checklist or [],
        }
        return api.record_decision(claim_id, thread_id, request)

    def screen(state: ClaimState, config: RunnableConfig) -> Json:
        claim_id, thread_id = ids(config)
        claim = claim_as_read(api.claim(claim_id))
        # Each receipt read once: the check and the claim agent get the same content.
        sent = api.receipts(claim_id)
        attached = receipt_content(sent, receipts)
        found, call = claude.screen([{"type": "text", "text": as_text(claim)}, *attached])
        record_call(claim_id, thread_id, call)
        if found is None:
            found_reason = "The check couldn't read the claim, so a person should look at it."
            flagged = True
        else:
            found_reason, flagged = found.reason, found.instructions_found
        verdict = "Instructions found" if flagged else "No instructions found"
        api.record_step(claim_id, thread_id, "screening", f"{verdict}. {found_reason}")
        if flagged:
            reason = (
                f"The hidden-instruction check referred this claim to a handler: {found_reason}"
            )
            check = {
                "label": "Instructions hidden in the claim",
                "result": "fail",
                "detail": found_reason[:500],
                "source": "Claim",
            }
            refer(claim_id, thread_id, reason, "hidden_instruction_check", SCREEN_SECTION, [check])
            return {"outcome": "referred"}
        start = f"Your claim is {claim_id}. Work it and record your decision."
        first = {"role": "user", "content": [{"type": "text", "text": start}, *attached]}
        return {
            "messages": [first],
            "outcome": "",
            "configuration": attempts_configuration(claim_id),
            "screened": receipt_ids(sent),
        }

    def screen_added(claim_id: str, thread_id: str, seen: list[str]) -> list[str]:
        """Check the files added since the first check, before a specialist can read them
        (a customer answers a handler's request at any time). The ones found clean join the
        screened list; one with instructions in it is never read, and the trace says so."""
        added = [r for r in api.receipts(claim_id) if str(r["receipt_id"]) not in seen]
        if not added:
            return seen
        claim = claim_as_read(api.claim(claim_id))
        content = [{"type": "text", "text": as_text(claim)}, *receipt_content(added, receipts)]
        found, call = claude.screen(content)
        record_call(claim_id, thread_id, call)
        if found is None or found.instructions_found:
            why = found.reason if found else "The check couldn't read a file added later."
            note = f"Instructions found in a file added later, which wasn't read. {why}"
            api.record_step(claim_id, thread_id, "screening", note)
            return seen
        api.record_step(
            claim_id,
            thread_id,
            "screening",
            f"No instructions found in the files added later. {found.reason}",
        )
        return [*seen, *receipt_ids(added)]

    def attempts_configuration(claim_id: str) -> Json:
        """The attempt's configuration, or the built-in one when the api has none yet."""
        try:
            found = api.configuration(claim_id)
        except ApiError:
            return {}
        return {k: found[k] for k in ("version", "instructions", "model", "effort")}

    def agent(state: ClaimState, config: RunnableConfig) -> Json:
        claim_id, thread_id = ids(config)
        if state["model_calls"] >= max_model_calls:
            reason = "The agent reached its limit of model calls without deciding."
            api.record_step(claim_id, thread_id, "error", reason)
            refer(claim_id, thread_id, reason, "claim_agent", "Claims manual: referral")
            return {"outcome": "referred"}
        chosen = state.get("configuration") or {}
        reply, call = claude.turn(
            str(chosen.get("instructions") or INSTRUCTIONS),
            tools,
            state["messages"],
            chosen.get("model"),
            chosen.get("effort"),
        )
        record_call(claim_id, thread_id, call)
        for text in texts(reply):
            api.record_step(claim_id, thread_id, "message", text)
        assistant = {"role": "assistant", "content": blocks(reply)}
        if reply.stop_reason == "refusal":
            api.record_step(claim_id, thread_id, "refusal", "The model declined to continue.")
            refer(
                claim_id,
                thread_id,
                "The model declined to work this claim.",
                "claim_agent",
                "Referral",
            )
            return {"messages": [assistant], "model_calls": 1, "outcome": "referred"}
        if reply.stop_reason != "tool_use":
            nudge = {"role": "user", "content": "Record your decision with record_decision."}
            return {"messages": [assistant, nudge], "model_calls": 1}
        return {"messages": [assistant], "model_calls": 1}

    def consult(
        claim_id: str, thread_id: str, kind: str, used: list[int], seen: list[str] | None
    ) -> Result:
        """Ask a specialist for its findings on the claim, its receipts and the trip. Each
        consult is a model call, counted against the attempt's limit in `used`. It reads only
        the receipts the hidden-instruction check has read (`seen`; all of them for a claim
        started before the list was kept)."""
        if used[0] >= max_model_calls:
            return Result("The model-call limit is reached: decide without it.", is_error=True)
        used[0] += 1
        specialist = cast(SpecialistKind, kind)
        claim = claim_as_read(api.claim(claim_id))
        trip = api.policy(claim_id).get("trip", {})
        facts = as_text({"claim": claim, "trip": trip})
        sent = api.receipts(claim_id)
        if seen is not None:
            sent = [r for r in sent if str(r["receipt_id"]) in seen]
        content = with_receipts(facts, sent, receipts)
        found, call = claude.specialist(specialist, content)
        record_call(claim_id, thread_id, call)
        if found is None:
            return Result(f"The {kind} specialist couldn't review this claim.", is_error=True)
        return Result(as_text(found.model_dump()))

    def act(state: ClaimState, config: RunnableConfig) -> Json:
        claim_id, thread_id = ids(config)
        calls = [b for b in state["messages"][-1]["content"] if b.get("type") == "tool_use"]
        results: list[Json] = []
        outcome: Outcome = ""
        payout = 0.0
        used = [state["model_calls"]]
        for block in calls:
            name, args = str(block["name"]), cast(Json, block.get("input") or {})
            api.record_step(claim_id, thread_id, "tool_call", f"{name} {as_text(args)}")
            if name == "search_memory":
                result = Result(recall(claim_id))
            elif name == "run_lookup_program" and programs is not None:
                ran = programs.run(str(args.get("program", "")))
                result = Result(ran.text, is_error=ran.is_error)
            else:
                result = run_tool(
                    api,
                    context,
                    claim_id,
                    thread_id,
                    name,
                    args,
                    lambda k: consult(claim_id, thread_id, k, used, state.get("screened")),
                )
            kind = "error" if result.is_error else ("lookup" if result.sources else "tool_result")
            api.record_step(claim_id, thread_id, kind, result.text, result.sources)
            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block["id"],
                    "content": result.text,
                    "is_error": result.is_error,
                }
            )
            if result.claim_after_decision is not None:
                outcome, payout = settled(result.claim_after_decision)
                remember(result.claim_after_decision)
        return {
            "messages": [{"role": "user", "content": results}],
            "model_calls": used[0] - state["model_calls"],
            "outcome": outcome,
            "payout": payout,
        }

    def settle(state: ClaimState, config: RunnableConfig) -> Json:
        claim_id, thread_id = ids(config)
        if state["outcome"] == "approved":
            try:
                api.pay(claim_id, thread_id, state["payout"])
            except ApiError as error:
                if error.status != PAUSED:
                    raise
                # Payouts were paused after the decision: hold it for a sign-off instead.
                api.hold(claim_id, thread_id, error.detail)
                api.record_step(claim_id, thread_id, "message", "Payouts are paused; held.")
                return {"outcome": "held"}
            api.record_step(claim_id, thread_id, "message", "Paid the approved payout.")
            return {"outcome": "decided"}
        if state["outcome"] != "held":
            return {}
        answer = interrupt({"claim_id": claim_id, "payout": state["payout"]})
        if answer == "signed_off":
            api.record_step(claim_id, thread_id, "message", "A handler signed off the payout.")
            return {"outcome": "signed_off"}
        note = latest_note(api.claim(claim_id))
        # The api withdrew the earlier decision. Unless told so, the model sees its own
        # record_decision call above and refuses to record another, looping to the limit.
        review = (
            "A senior handler sent your decision back with this note. Your earlier decision has "
            "been withdrawn and is no longer on record. Check the note against the wording and "
            "the manual, then call record_decision again with your new decision, even if it's "
            f"the same as before:\n\n{note}"
        )
        # The new decision gets its own allowance of model calls: the first run's are spent, and
        # a send-back that inherited them would stop at the limit before deciding again.
        again: Json = {
            "messages": [{"role": "user", "content": review}],
            "outcome": "",
            "model_calls": -state["model_calls"],
        }
        if "screened" in state:
            again["screened"] = screen_added(claim_id, thread_id, state["screened"])
        return again

    graph = StateGraph(ClaimState)
    graph.add_node("screen", screen)
    graph.add_node("agent", agent)
    graph.add_node("act", act)
    graph.add_node("settle", settle)
    graph.add_edge(START, "screen")
    graph.add_conditional_edges("screen", lambda s: END if s["outcome"] else "agent")
    graph.add_conditional_edges("agent", after_agent)
    graph.add_conditional_edges("act", lambda s: "settle" if s["outcome"] else "agent")
    graph.add_conditional_edges("settle", after_settle)
    return graph.compile(checkpointer=checkpointer)


def receipt_ids(receipts: list[Json]) -> list[str]:
    return [str(r["receipt_id"]) for r in receipts]


def after_settle(state: ClaimState) -> str:
    """Decide again after a send-back, wait again after a paused payment, or finish."""
    if not state["outcome"]:
        return "agent"
    return "settle" if state["outcome"] == "held" else END


def after_agent(state: ClaimState) -> str:
    """Run the model's tool calls, or stop once the claim is referred."""
    if state["outcome"]:
        return END
    last = state["messages"][-1]
    has_calls = last["role"] == "assistant" and any(
        b.get("type") == "tool_use" for b in last["content"]
    )
    return "act" if has_calls else "agent"


def settled(claim: Json) -> tuple[Outcome, float]:
    """Where a recorded decision left the claim: to pay, held for sign-off, or decided."""
    decision = cast(Json, claim.get("decision") or {})
    payout = float(decision.get("payout") or 0)
    status = claim.get("status")
    if status == "waiting_for_sign_off":
        return "held", payout
    if decision.get("decision") == "approve" and status == "in_progress":
        return "approved", payout
    return "decided", payout


def blocks(reply: Message) -> list[Json]:
    """The reply's content as sent back to the API next turn, unchanged."""
    return [block.model_dump(mode="json", exclude_none=True) for block in reply.content]


def texts(reply: Message) -> list[str]:
    return [b.text for b in reply.content if b.type == "text" and b.text.strip()]


def latest_note(claim: Json) -> str:
    sent_back = cast(list[Json], claim.get("sent_back_decisions") or [])
    return str(sent_back[-1]["note"]) if sent_back else "(no note)"
