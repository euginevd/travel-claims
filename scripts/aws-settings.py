"""One environment's Terraform settings on the landing zone, for the aws workflow's plan job.

python3 scripts/aws-settings.py <dev|test|prod>   prints TF_VAR_<name>=<value> lines for $GITHUB_ENV

Two sources: infra/aws/_settings/<environment>.json, reviewed like any code, and what the landing
zone vends into the GitHub environment. A vended value that's missing stops the run by name. The
lines replace every optional repository variable, so one meant for the sandbox never reaches test
or prod. A standalone account (STANDALONE=true) uses the repository variables instead, and is dev
only (decision 82)."""

import json
import os
import sys
from pathlib import Path

SETTINGS = Path(__file__).resolve().parents[1] / "infra/aws/_settings"
# The landing zone's name for each value, and the units' variable for it.
VENDED = {
    "PERMISSIONS_BOUNDARY_ARN": "permissions_boundary_arn",
    "VPC_ID": "vpc_id",
    "SUBNET_IDS_JSON": "subnet_ids",
    "TAGS_JSON": "tags",
}
# Vended only where a unit needs it: the EKS boundary, for the kubernetes unit (decision 97).
OPTIONAL = {"EKS_PERMISSIONS_BOUNDARY_ARN": "eks_permissions_boundary_arn"}


def lines(environment: str, given: dict[str, str]) -> list[str]:
    """The environment's settings and vended values as TF_VAR lines; none when standalone."""
    if given.get("STANDALONE") == "true":
        if environment != "dev":
            raise SystemExit(f"{environment} needs the landing zone: unset STANDALONE")
        return ["TF_VAR_standalone=true"]
    missing = [name for name in VENDED if not given.get(name)]
    if missing:
        raise SystemExit(
            f"The landing zone hasn't vended {', '.join(missing)} into the {environment} "
            "environment. No landing zone? Set the repository variable STANDALONE to true."
        )
    settings = json.loads((SETTINGS / f"{environment}.json").read_text(encoding="utf-8"))
    values = settings | {name: given[env] for env, name in VENDED.items()}
    values |= {name: given[env] for env, name in OPTIONAL.items() if given.get(env)}
    found = ["TF_VAR_standalone=false"]
    for name, value in values.items():
        text = value if isinstance(value, str) else json.dumps(value)
        # A line break would start another variable in GITHUB_ENV.
        if "\n" in text or "\r" in text:
            raise SystemExit(f"{name} has a line break")
        found.append(f"TF_VAR_{name}={text}")
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("dev", "test", "prod"):  # noqa: PLR2004
        raise SystemExit(__doc__)
    print("\n".join(lines(sys.argv[1], dict(os.environ))))
