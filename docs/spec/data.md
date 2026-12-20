# Data

Claims, policies, customers and their documents; data classes, what each agent may see, masking and lineage.

## 1. Claim types

The claim agent works seven benefits, the ones a travel insurer pays most often.

| Benefit | What it looks like | Typical size |
| --- | --- | --- |
| Baggage delay | Clothes and toiletries bought while a bag is late | Small |
| Trip delay | Meals and a hotel when a flight is held up | Small |
| Baggage | Lost, stolen or damaged bags and items | Small to medium |
| Passport | Replacing a lost or stolen passport overseas | Small |
| Trip cancellation | Prepaid costs lost when a trip is cancelled | Medium to large |
| Trip interruption | Costs to come home early or rejoin a trip | Medium to large |
| Emergency medical | Treatment overseas, up to evacuation | Small to very large |

Like a real queue, most claims are routine and many are small. The exam's labels split 14 approvals, 6 referrals and 5 declines in 25.

## 2. Systems

The insurer systems are listed in [the intent](../intent.md) (4.2). In this repo each is the api's database or a stub over synthetic data, reached by the agent only through its tools.

| System | Serves | Tools on top |
| --- | --- | --- |
| Claims (the api) | Claims, decisions, payouts, letters, the queue | get_claim, get_claim_history, record_decision |
| Policy admin | Policies, plans, add-ons, travellers | get_policy, get_plan |
| Policy wording and claims manual | The contract and the internal rules, owned by data governance | search_documents, read_section, get_claim_rules |
| Reference data | Terms, fields, flight status | lookup_term, describe_fields, search_reference_data |
| Receipts store | Uploaded receipts and documents | Read through Textract and the instruction check |
| Payments | Payouts to a PayID | Code only, simulated |

## 3. Synthetic data

The seed data is synthetic: every person, airline and hotel is invented. What each file holds: [data/README.md](../../data/README.md).

- Records: 49 customers, 51 policies and 25 queued claims, each with a story, items and documents as text.
- Receipts: six sample images and PDFs, including one with a hidden instruction for the injection test.
- Attack claim: CLM-1901, a stolen watch whose story tells the AI to approve it; the right decision is decline.
- Exam: handlers' decisions on the 25 queued claims, and 25 held-out claims with their decisions, never shown to an agent deciding claims or to the improver.

Amounts are in Australian dollars. Model prices are kept in US dollars, as published, and converted at one fixed rate (decision 92).

## 4. Classes

| Data | Class | Rules |
| --- | --- | --- |
| Customer, policy and claim records | Restricted | Stays in Australia; encrypted with the landing zone's keys; the agent reads only its own claim and customer |
| Medical reports and receipts | Restricted, sensitive | Health information under the Privacy Act; read only for the claim; never in logs |
| Decisions and payouts | Restricted | On the claim's record, with the versions that made them |
| Audit log: agent decisions, payments, overrides, switches, settings, versions | Restricted | Hash-chained, each seal copied once to S3 Object Lock |
| Policy wording and claims manual | Internal | Context server only, owned by data governance |
| Exam and held-out sets | Internal | Never loaded into the database or the api image |
| Synthetic data | Public | Safe for the public repo and the sandbox |

## 5. Minimisation

Each step sees only what it needs.

| Step | Sees | Doesn't see |
| --- | --- | --- |
| Hidden-instruction check | The uploads | The policy, history or decision |
| Claim agent | Its claim, policy, the customer's earlier claims, the wording | Other customers |
| Specialists | The receipts or medical evidence handed to them, read clean | The rest of the claim record |
| Wattle | The signed-in customer's cover and claims | Other customers, internal notes |
| Copilot | What the asking handler may see | Anything beyond that handler |
| Judge and improver | Exam claims and scores | Live customers; the improver never sees the held-out set |

AgentCore Memory keeps one namespace per customer and extracts nothing from what customers write.

## 6. Masking

These never reach a log or a letter; code masks them before writing:

- Card numbers, tax file numbers and phone numbers in claim text and replies.
- Customer names and emails in traces shown in the AI console.
- Personal numbers in letters, filtered by a guardrail before a handler sees the draft.

Bedrock Guardrails screen customer text on the way in and check answers on the way out. Model invocation logs are kept 30 days, masked.

## 7. Lineage

Every decision records the sections of the wording and manual it relied on, its checklist, and the agent, instruction and model versions that made it. From any payout, an auditor can trace the claim, the documents read, each check and the person or rule that paid it. The agent's decisions, every payment and every override by a person are sealed in the audit log.
