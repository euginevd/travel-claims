# 0104. Three containers on a laptop

**Status:** Superseded by [0116](../0116-hosting.md), 25 December 2026. Accepted 24 December 2026.

## Context

`docker compose up` started nine containers: the database, four Python services and four web apps. That's a lot to read in Docker Desktop for one app, beside other projects' stacks.

## Decision

Compose runs three containers, named for the project (`travel-claims`):

- `web`: one nginx serving the project page and the three web apps, each on its own port with its own `nginx.conf`.
- `app`: the api, context layer, agent and Copilot, run side by side by `deploy/container/app/start.py`.
- `db`: PostgreSQL.

AWS and Kubernetes don't change: each app keeps its own image there, from `apps/<app>/Dockerfile`.

## Rationale

It's easier to see and run. The separation that matters is kept inside `app`: each service runs as its own user and is given only its own settings, so the Copilot still holds no api key (spec 22), only the api has receipts, and the evaluation answers are readable by the api alone (spec 24).

## Implications

- A service that stops is started again by itself. A new image, or a changed setting, restarts all four.
- The four share a network address, so they reach each other on 127.0.0.1. Compose never limited which service could call which; Kubernetes' network policies do.
- `docker compose logs app` holds all four logs, each line marked with its service.
- The app and web images repeat the build steps in `apps/<app>/Dockerfile`: change both.
- `app` starts as root, an exception to the rule that images run as a non-root user: `start.py` needs it to hand each service to its own user. It keeps only the capabilities for that, and no service runs as root.
- The project was called `undercover`, so its volumes were `undercover_postgres-data` and `undercover_receipts`. The new ones start empty and are seeded again. Stop the old stack first (`docker compose -p undercover down`, without `-v`); to keep its data, copy each volume to its `travel-claims_` name before starting.
