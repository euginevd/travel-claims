# app: the api, the policy lookups, the agent and the Copilot, for a laptop. Build from the repo root:
#   docker build -f deploy/container/app/Dockerfile .
# AWS and Kubernetes still runs each one apart, from its own apps/<app>/Dockerfile.
FROM ghcr.io/astral-sh/uv:0.14.0-python3.14-trixie-slim@sha256:e77ac878fd4efce2e1def4c187ce5c96b81ad57ef7a744adb29e668650479e02 AS build
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY apps/api/pyproject.toml apps/api/
COPY apps/agent/pyproject.toml apps/agent/
COPY apps/context/pyproject.toml apps/context/
COPY apps/copilot/pyproject.toml apps/copilot/
RUN uv sync --frozen --no-dev --no-install-workspace
COPY apps/api apps/api
COPY apps/agent apps/agent
COPY apps/context apps/context
COPY apps/copilot apps/copilot
RUN uv sync --frozen --no-dev --no-editable

FROM python:3.14.10-slim-trixie@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604
# Debian's security fixes since the base image was built, and no pip: the app runs from its own .venv,
# and pip bundles its own urllib3, msgpack and setuptools, which the image scan flags.
RUN apt-get update && apt-get upgrade -y --no-install-recommends && rm -rf /var/lib/apt/lists/* && python -m pip uninstall -y pip
# One user each, so none can read another's settings or files (start.py).
RUN useradd --system --user-group --uid 10001 api \
  && useradd --system --user-group --uid 10002 context \
  && useradd --system --user-group --uid 10003 agent \
  && useradd --system --user-group --uid 10004 copilot \
  && install -d -o 10001 -g 10001 -m 700 /home/api /srv/api \
  && install -d -o 10002 -g 10002 -m 700 /home/context \
  && install -d -o 10003 -g 10003 -m 700 /home/agent \
  && install -d -o 10004 -g 10004 -m 700 /home/copilot \
  && install -d -o 10001 -g 10001 -m 700 /data/receipts
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
# The api's alone: the records seeding loads, and the labelled sets evaluations score against. The agent
# never sees their answers (spec 24), and the security claim's decision isn't here at all.
COPY --chown=10001:10001 data/records/claims.json data/records/policies.json data/records/customers.json data/records/handlers.json data/records/engineers.json data/records/company.json /srv/api/data/records/
COPY --chown=10001:10001 data/evals/decisions.json data/evals/held_out_claims.json data/evals/held_out_decisions.json /srv/api/data/evals/
COPY --chown=10001:10001 data/security/claims.json data/security/policies.json data/security/customers.json /srv/api/data/security/
COPY --chown=10001:10001 data/redteam/attacks.json /srv/api/data/redteam/
# The agent's red team.
COPY data/redteam/attacks.json /app/data/redteam/
COPY data/redteam/receipts /app/data/redteam/receipts
COPY deploy/container/app/start.py /app/start.py
ENV PATH=/app/.venv/bin:$PATH PYTHONUNBUFFERED=1 SEED_DATA_DIR=/srv/api/data RECEIPTS_DIR=/data/receipts
EXPOSE 8000 8006 8080 8090
HEALTHCHECK --interval=10s --timeout=12s --retries=6 --start-period=180s --start-interval=2s CMD ["python", "/app/start.py", "health"]
# Root only so start.py can hand each service to its own user; none of them runs as root.
# nosemgrep: last-user-is-root trivy:ignore:DS-0002
USER root
CMD ["python", "/app/start.py"]
