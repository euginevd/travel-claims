# Runbooks

What to do when, one page each, all on [the template](template.md). Below them: who owns what, what's watched, incidents, cost and recovery.

| Runbook | Use when |
| --- | --- |
| [Switch the agent off, and back on](switch-the-agent-off.md) | The agent must stop deciding claims |
| [Pause and resume payouts](pause-payouts.md) | No more money may go out |
| [Roll back a version](roll-back.md) | A new version made decisions worse |
| [Replay claims after an outage](replay-claims.md) | Claims are waiting or stopped partway |
| [Suspected prompt injection](suspected-prompt-injection.md) | Text in a claim may have steered an agent |
| [Wrong payout or data exposure](wrong-payout-or-data-exposure.md) | Money or customer data went where it shouldn't |
| [Rotate or revoke credentials](rotate-credentials.md) | A key may have leaked, or a rotation is due |
| [Signer compromised, or an image must not deploy](signer-compromised.md) | The sign workflow may be misused, or a signed image must not run again |
| [Deploy to dev and tear it down](deploy-and-tear-down.md) | Setting up or removing the AWS build (switched off) |
| [Set up the coding agent's identity, review and model evals](coding-agent.md) | Before the agent opens pull requests as itself, or to revoke it |

## Ownership

| Role | Owns |
| --- | --- |
| Head of claims operations | The claims rules, the approval limit and the rollout stage |
| Senior handlers | Sign-offs over the limit, the agent switch, the payout pause |
| AI engineers | Agent quality, the exam, the red team, model choice |
| Data governance | The policy wording and claims manual behind the context server |
| Security team | New data flows, the threat model, incident response |
| Platform team | The landing zone, identity, network and shared tooling |
| On-call engineers | Incidents in business hours plus on-call; not 24/7 critical, since a claim can wait and nothing is lost |

## Monitoring

The AI console is the dashboard, with CloudWatch and CloudTrail behind it and logs to the insurer's SIEM.

The alarms below are the design. Today the AI console raises alerts for stalled runs, guardrail spikes, the daily budget and the audit chain, and CloudWatch alarms on errors and throttles where the app is deployed.

| Signal | Alarm when |
| --- | --- |
| Claims waiting for the agent | Any claim waits more than 15 minutes |
| Stalled or failed runs | Above 5% in an hour |
| Guardrail blocks and instruction-check hits | A spike above the normal rate |
| Tool denials at Gateway | Any, since they mean an agent reached too far |
| Guardian holds | Any, reviewed the same day |
| Override rate | Up more than 10 points week on week |
| Paid alone | A day's total well above normal (Key figures) |
| Model cost | Daily budget reached, which switches the agent off and refuses every way of starting it |
| Audit chain | Any record changed or missing |

## Incidents

| Severity | Example | First move |
| --- | --- | --- |
| 1 | Money paid wrongly, or customer data exposed | Pause payouts; switch the agent off; security told at once; CPS 234 assessment for APRA notice within 72 hours |
| 2 | Injection changed a decision, or a wrong amount reached a handler | Switch the agent off; review decisions since the last good version |
| 3 | Agent down or slow | Claims wait, and handlers keep deciding the ones already referred; replay the queue after. Deciding the rest by hand isn't built yet ([#197](https://github.com/euginevd/travel-claims/issues/197)) |
| 4 | Cost or quality drift | Lower the budget or roll back a version through the pipeline |

Incidents follow the insurer's own process; this table sets the agent-specific first moves.

## Cost

- Per claim: under a cent of Claude on Haiku, a few cents on Sonnet; Textract about 1.5 cents a page.
- Per day: a daily model budget that can be lowered but never raised past its cap; reaching it switches the agent off.
- Per month: a budget alert per account at 50%, 80% and 100% of forecast.
- Idle: close to nothing, since Lambda and AgentCore run per use; the private network is the main fixed cost, and the landing zone carries it.
- Reported: cost per claim and per agent in the AI console, against handler time saved.

Figures are from [costs.md](../costs.md) in Australian dollars.

## Recovery

| Item | Target |
| --- | --- |
| Tier | Important, not critical: claims can wait. Handlers working them by hand is the planned fallback ([#197](https://github.com/euginevd/travel-claims/issues/197)) |
| Primary | Sydney, across availability zones |
| Standby | Later: copies in Melbourne. For now, Sydney's availability zones |
| Recovery time | Within four hours |
| Data loss | No decisions or payouts lost; a stalled claim restarts from its saved progress |
| Tested | Agent switch and payout pause drilled quarterly; failover yearly |

Whatever fails, no claim is lost and nothing is paid twice.
