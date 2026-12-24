# Docs

The docs follow [Diátaxis](https://diataxis.fr/), as in [landing-zones](https://github.com/euginevd/landing-zones/blob/main/docs/README.md) and [aml-agents](https://github.com/euginevd/aml-agents/blob/main/docs/README.md): each page is one type, so you know what you'll get before you open it.

| Type | For | Where |
| --- | --- | --- |
| How-to | Getting a job done | [Runbooks](runbooks/README.md), [plan skeleton](skeleton-plan.md) |
| Reference | Looking something up | [Spec](spec/README.md) ([agents](spec/agents.md), [data](spec/data.md), [platform](spec/platform.md), [security](spec/security.md), [assurance](spec/assurance.md)), [features](features.md), [threat model](threat-model.md), [red-team report](redteam-report.md), [DevSecOps checklist](checklist.md), [costs](costs.md), [code standards](code-standards.md), [design system](design-system.md) |
| Explanation | Understanding why | [Intent](intent.md), [decision records](decisions/README.md), [buy before build comparison](buy-before-build.md), [lessons](lessons.md), [red-team proposal](proposal-redteam.md) |

## Conventions

- One shape per type: runbooks follow the [runbook template](runbooks/template.md), and decision records keep the five headings the [decisions index](decisions/README.md) names. `scripts/tests/test_docs.py` checks each one keeps its headings, is in its index, and that every relative link resolves.
- The rules in the spec, the features and `AGENTS.md` are numbered so code and reviews can cite them, and the numbers never change.
- Plain Australian English, one idea per page. Link to the page that owns a fact instead of repeating it.
- The root README follows the outline shared with landing-zones and aml-agents: title and pitch, the problem, how it works, architecture, security, operations, run it locally, status and evidence, repository map, companion projects. It reads top to bottom, and long reference tables sit in collapsible sections. Test, exam and red-team counts are written by `scripts/readme-counts.py` and checked by the Python tests in CI, never typed by hand.
