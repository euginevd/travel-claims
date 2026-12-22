# Agents

Which agents there are, how a claim moves through them, the tools each can use, and where code and people take over.

## 1. Pattern

One claim agent with tools does the judgement, with code on both sides of it. A claim takes the same path every time, so a handler or auditor can see what happened and why.

1. The hidden-instruction check reads every upload; Textract turns receipts into text.
2. The claim agent works the claim with its tools and asks a specialist when it needs one.
3. It records one decision: approve, decline or refer, with reasons and a checklist.
4. Code works out the payout. The guardian checks an approval under the limit; code pays it once.
5. Anything over the limit, referred or held by the guardian goes to a handler.

Only the claim agent and the Copilot loop through tools; the rest are single model calls or code.

## 2. Agents

| Agent | Who it serves | Job | Model | Never |
| --- | --- | --- | --- | --- |
| Wattle | Customers | Answers about cover and claims, citing the policy; names one action from a fixed list | Claude, single call | Changes a claim or promises a payout |
| Hidden-instruction check | Every claim | Reads uploads for text meant to steer a model | Claude Haiku | Sees the claim's decision |
| Claim agent | Every claim | Checks cover, receipts, history and rules; decides with reasons | Claude Sonnet to start with; Compare picks the cheapest that meets the targets | Pays, or reads another customer's claim |
| Documents specialist | The claim agent | Reviews receipts and documents for a claim | Claude Haiku | Decides the claim |
| Medical specialist | The claim agent | Reviews medical claims and reports | Claude Haiku | Decides the claim |
| Drafting assistant | Customers and handlers | Drafts claims, letters and document requests | Claude Haiku | Sends anything itself |
| Copilot | Handlers | Answers and acts as the handler who asked | Claude | Acts without a confirm card |
| Judge | AI engineers | Grades explanations on the exam | Claude Haiku | Keeps a version or pays |
| Improver | AI engineers | Proposes instruction changes from failed exam claims | Claude | Sees the held-out set |

Code, not agents: the dispatcher (works the queue, a few claims at once), the payout rules, the guardian and the audit log.

## 3. Rungs

Each part sits on the lowest rung that does the job.

| Part | Rung | Why this rung, and not lower |
| --- | --- | --- |
| Payout, limits, duplicates, guardian | Code | Fixed answers |
| Hidden-instruction check, specialists, drafting, judge | Model call | Reading and judging text, no tools needed |
| Wattle | Model + retrieval | Answers from the policy wording, cited |
| Claim agent | Agent + tools | What to check next depends on what it finds |
| Copilot | Agent + tools | Each handler's question needs different lookups |
| Decision over the limit | Handler | A person owns large payouts |

### 3.1 Proof case

A claim code alone can't work, used in the walkthrough and the exam:

1. Oliver claims for clothes bought in Queenstown after his bag was delayed, with receipts and the airline's delay report.
2. The claim agent reads his policy and plan, and finds delayed baggage covered after 12 hours.
3. It reads the airline report to confirm the delay, and the receipts to check what was bought and when.
4. It works out the payout with calculate_payout, from the lines it judged covered.
5. It checks his claim history and finds this is his third claim in a year, so it refers the claim with its reasons instead of paying.
6. A senior handler asks the Copilot about the history, then approves.

None of steps 2 to 5 could be scripted upfront: each check depends on the last answer.

## 4. Anatomy

| Part | What it is | In repo |
| --- | --- | --- |
| Instructions | The agent's role, steps and what it must never do | [instructions.md](../../apps/agent/src/undercover_agent/instructions.md) |
| Tools | Claim tools in the agent; policy lookups in the context MCP server behind Gateway | tools.py, apps/context |
| Models | One model module: the Anthropic API locally, Bedrock on AWS | models.py |
| Card | What each agent is, its tools and limits, shown in the AI console | Agents map |

The agents share one service, `apps/agent`, with one module for each job.

## 5. Versioning

The repo is the master copy. A change to the instructions, a tool or a model is a pull request.

1. The pull request runs the exam; the floors must hold.
2. The improver's proposals are kept only if the exam and the red team still hold.
3. Each version is named by what it changed, on the Versions page.
4. Rollback is a switch back to the last good version.
5. Every decision records the agent, instruction and model version that made it.

## 6. Identity

| Direction | How | Example |
| --- | --- | --- |
| Inbound | The api calls the agent with a machine token from AgentCore Identity | Only the api can start a claim's run |
| Outbound | Each app has its own workload identity and role | The agent can't call the payments code |
| On behalf of | The Copilot's Gateway takes the handler's own token | A handler sees only what they may |
| Credentials | Token vault, short-lived, never in code | No shared long-lived key |
| Audit | Every step logs the agent, claim, version and trace | Which agent did what, for whom |

## 7. Tools

| Tool | Used by | Access |
| --- | --- | --- |
| get_claim, get_policy, get_claim_history | Claim agent | Its own claim and customer only |
| get_claim_rules, get_plan, lookup_term, describe_fields | Claim agent | Read only |
| search_documents, read_section, search_reference_data | Claim agent, Wattle | Policy wording and manual, read only |
| check_documents, review_medical | Claim agent | Asks a specialist; only receipts the instruction check has read |
| find_duplicate_receipts | Claim agent | Code: perceptual match across claims |
| calculate_payout | Claim agent | Code: payout rules |
| record_decision | Claim agent | Once per claim; an approval must match calculate_payout |
| Pay | Nobody: code only | After the limit, pause switch and guardian |

Cedar rules at Gateway allow each caller only its own tools.

## 8. Handoffs

| Handoff | From, to | Holds |
| --- | --- | --- |
| Screened files | Instruction check, claim agent | Only files read clean |
| Specialist review | Specialist, claim agent | Findings on documents or medical evidence |
| Decision | Claim agent, api | Decision, payout, sections relied on, reason, checklist, customer requests |
| Hold | Guardian, handler | The approval and why it was held |

A decision that doesn't validate isn't recorded.

## 9. Failures

| Failure | What happens |
| --- | --- |
| Agent stalls | A heartbeat hands the claim back for Retry after 90 seconds |
| Model or AgentCore down | The claim waits, then the agent picks it up from its last saved step |
| Daily budget reached | The agent switches off and nothing that calls a model starts, however it's asked for; claims wait until the next day |
| Decision fails its checks | Not recorded; the claim goes to a handler |
| Guardian holds an approval | Waits for a senior handler, with the reason |
| Agent switch off | No agent takes a claim by itself; claims wait until it's back on |

Whatever fails, no claim is lost and nothing is paid twice. A handler can decide a claim the agent hasn't worked (waiting while the agent is switched off, or stalled before a decision), within the same limits as a referral, and the agent can't then take it up.

## 10. Handler step

| Outcome | What happens |
| --- | --- |
| Sign off | A held payout is paid, once |
| Send back | The claim goes back to the agent with the handler's note |
| Override | The handler's decision stands, with a reason code; it can feed the exam |
| Decide by hand | A claim the agent hasn't worked, while it's switched off or after it stalled: approve or decline with a reason code, within the handler's approval limit, as for a referral |
| Request documents | The customer is asked, in plain words |

Over the limit, only a senior handler can sign off.
