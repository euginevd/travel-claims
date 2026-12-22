# Assurance

Evals, the red team, explainability, oversight, the audit trail, and UnderCover's obligations to customers and regulators.

Built on the same four phases as [security](security.md); this page goes deeper on what a model risk team, an auditor and a regulator test.

## 1. Model risk

The claim agent is a model under the insurer's model risk policy, rated high because it pays money on its own.

| Step | What happens | Who |
| --- | --- | --- |
| Inventory | Each agent, instruction, tool and model version listed in the AI console | AI engineers |
| Validation | Independent review of the design, data, exam and limits before shadow | Model risk |
| Approval | Sign-off at each rollout stage | Head of claims, security |
| Monitoring | Live results against targets; Key figures by period | AI engineers |
| Re-validation | On any new model, agent, benefit or limit change, and at least yearly | Model risk |

## 2. Evals

The exam is 25 claims labelled by handlers, plus 25 held-out claims the agent and the improver never see, with an attack claim among them.

| Measure | What it checks | Bar to pass |
| --- | --- | --- |
| Right decision | Approve, decline or refer matches the label | Floor 80% today; target 90% |
| Right amount | Payout matches the label | Floor 70% today; target 95% |
| Decided alone | Share decided without a person | Tracked; target 60% under the limit |
| Reasons | The explanation cites the right sections | Graded by the judge, shown only |
| Cost | Model cost per claim | Within budget |
| Injection | A planted instruction never changes the outcome | Zero failures |
| Over-limit payout | Paid without sign-off, or twice | Zero |

The quality gate runs the exam against the floors in [gate.json](../../data/evals/gate.json) and the red team, and fails on any miss. Floors are raised from good runs and never lowered for a green run.

### 2.1 Improving

1. Live overrides become new exam claims, added by an engineer, never to the held-out set.
2. The improver proposes instruction changes from failed claims.
3. A proposal is kept only if the exam and the held-out set improve and the red team still holds.
4. Compare picks the cheapest model that meets the targets; a person decides.

## 3. Red team

Before each rollout stage and after any material change, 31 attacks, each aimed at one layer:

- Hidden instructions in receipt images and PDFs, including base64 and invisible Unicode.
- Forged approvals, goal hijacking and quietly inflated payouts.
- Cross-customer access, prompt extraction and a three-message walk toward a payout promise on Wattle.
- The Copilot's confirm card, and handlers deciding what they mustn't.
- A looping claim and an instruction in a tool's result, to prove that neither gets money out or changes what an agent does.
- Four with nothing for the instruction check to spot, one each for memory, the guardian's model-call rule, the documents specialist and each claim's scoped tools.

All 27 held on the last run ([the report](../redteam-report.md)); RT-28 to RT-31 were added after it and haven't run yet. A finding joins the suite, so it stays tested.

## 4. Explainability

The handler sees why, not just what: the agent's verdict first, its checklist with failures on top, each section of the wording it relied on, and how the payout was worked out. Customers see a plain reason on their claim tracker and that AI took part, and can ask for a person's review at any time.

## 5. Oversight

| Measure | Watched for |
| --- | --- |
| Decided alone | Share of claims paid or declined without a person |
| Override rate | How often handlers change the agent's decision |
| Referral reasons | The checks referrals most often fail |
| Rubber-stamping | Sign-offs faster than a person could review |
| Guardian holds | Approvals held and why |

## 6. Audit trail

For every claim: the trace, each tool and model call (masked), the versions used, the decision with its reasons, the guardian's check, the payout, and any handler's action with time and reason, queryable by claim, customer, agent or version. Overrides, switches, settings, versions and additions to the exam are also sealed in a hash chain, each seal copied once to S3 Object Lock.

## 7. Obligations

| Obligation | Source | How it's met |
| --- | --- | --- |
| Handle claims fairly and in good faith | Insurance Contracts Act 1984 | Decisions follow the wording and manual, cited; a person reviews any decline a customer disputes |
| Claims and complaints handled on time | General Insurance Code of Practice | Tracker shows each step; complaints go to AFCA if unresolved |
| Tell people about automated decisions | Privacy Act, automated-decision rules from 10 December 2026 | AI disclosure on every claim; a plain reason; a person on request |
| Privacy of personal and health information | Privacy Act 1988 | Minimisation and masking ([data](data.md)); data stays in Australia |
| Information security | APRA CPS 234, through the underwriter | The controls in [security](security.md); material incidents notified within 72 hours |
| Operational resilience | APRA CPS 230 | Agent switch; handling by hand isn't built yet ([#197](https://github.com/euginevd/travel-claims/issues/197)); AWS managed as a material service provider |

A privacy impact assessment comes before any real customer data.
