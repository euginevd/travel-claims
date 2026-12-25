# 0072. A recent trip for demo claims

**Status:** Withdrawn 25 December 2026: the demo trip is described in the data README. Accepted 18 November 2026.

## Context

The test customer's older trips were past the filing window.

## Decision

The test customer's Kenya and Sri Lanka trips are past the 90-day filing window, so a claim made live on them is declined as late. A Premium trip to Queenstown (5 to 15 November 2026, POL-2030) and two fictional documents for it (a store receipt and the airline's delayed-baggage report, `data/sample-receipts/05` and `06`, made by `make_queenstown.py`) give a claim that's on time; a database seeded earlier gets the new policy at start. Oliver already has two claims this year, so a third goes to the investigations unit under Claims manual 9: the agent says so and that it looks payable, which shows the human in the loop. Also: the agent's memory skips claims that no longer exist (a demo reset removes them), and the claim history now includes the customer's other claims here, never for an evaluation copy.

## Rationale

A demo claim has to be on time, or the agent declines it before doing any of its work.

## Implications

A live demo claim ends with a person, since it's the customer's third this year.
