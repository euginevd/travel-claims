# Buy before build: the claim agents

Two bought products compared with the claim agents in this repo, for [decision 103](decisions/0103-buy-before-build-exception.md). The group's principle "buy before build" ([PRI-003](https://github.com/euginevd/reef-architecture/blob/main/principles/pri-003-buy-before-build.md)) asks for it.

This is a desk comparison of the vendors' public pages, read on 24 December 2026. Nobody contacted a vendor or tried a product. "Not stated" means the pages linked here don't say, not that the product can't do it.

## Result

Neither product fits, going by its page. Five Sigma Clive comes close, because it lists Australian hosting.

## What a product has to do

1. Keep Restricted claims data under our control, in our own accounts.
2. Keep payments out of the model's reach. The agent decides, and code checks the limits and pays, once at most ([decision 4](decisions/0004-agent-decides-code-pays.md)).

## Comparison

| | [Five Sigma Clive](https://fivesigma.ai/clive/) | [Shift Claims](https://www.shift-technology.com/solutions/claims) |
| --- | --- | --- |
| What it does | AI agents that analyse insurance claims, act on them and move them along | AI agents that assess, prioritise and advise on claims, and act on them |
| Travel claims | Travel insurance is in the site's menu. Not stated for Clive itself | Not stated |
| Payments | Automates payment workflows | Agents prepare payments, for a person or for automation to carry out |
| Payment limits | Not stated | Not stated |
| A person's part | Can hand decisions to a claims adjuster. A human check is optional on first reports of a claim | Agents work beside people |
| Hosting | The vendor's cloud, on Google Cloud. Australia is one of four locations listed | Not stated |
| Runs in our own accounts | Not stated | Not stated |
| Who holds the encryption keys | Not stated | Not stated |
| Model | Google's Gemini, on Vertex AI | Not stated |
| Connects to other systems | Yes, by API | Yes, by API |
| Price | Not stated | Not stated |
| **Fits?** | **Close, but no** | **No** |

## Why neither fits

- **Five Sigma Clive:** Australian hosting would keep the data in the country, but in the vendor's cloud and not our accounts. It automates payment workflows, and its page doesn't say what limits apply or whether code outside the model enforces them.
- **Shift Claims:** its agents prepare the payments, and we keep that step in code. Its page doesn't say where claims data is held.

## What would change this

A product that runs in our own accounts and leaves the limits and the payment to our code. If a vendor's pages come to say that, compare it again and update decision 103.
