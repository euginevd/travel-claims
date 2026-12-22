"""Dev, test and prod on the landing zone (decisions 78 and 79): each has reviewed settings,
the workflows for all three exist, prod runs only behind its gate (decision 96), and nothing on AWS
can use the Anthropic API."""

import json
import re
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
INFRA = ROOT / "infra/aws"
ENVIRONMENTS = ("dev", "test", "prod")
VENDED = {
    "PERMISSIONS_BOUNDARY_ARN": "arn:aws:iam::111122223333:policy/tcla-test-boundary",
    "VPC_ID": "vpc-0aa",
    "SUBNET_IDS_JSON": '["subnet-0aa", "subnet-0bb"]',
    "TAGS_JSON": '{"app_code": "tcla"}',
}


def settings(environment: str) -> dict[str, Any]:
    return json.loads((INFRA / f"_settings/{environment}.json").read_text(encoding="utf-8"))


def workflow(name: str) -> dict[str, Any]:
    text = (ROOT / f".github/workflows/{name}.yml").read_text(encoding="utf-8")
    return yaml.safe_load(text)


def declared() -> set[str]:
    """Every variable a unit declares."""
    units = [p for p in INFRA.glob("*/*.tf") if not p.parent.name.startswith("_")]
    return {
        name
        for p in units
        for name in re.findall(r'^variable "(\w+)"', p.read_text(encoding="utf-8"), re.M)
    }


@pytest.mark.parametrize("environment", ENVIRONMENTS)
def test_each_environment_sets_everything_the_sandbox_can(environment: str) -> None:
    # A repository variable is for the sandbox: one this file doesn't set would reach test or prod.
    own = {"project", "environment", "region", "network", "encryption_keys"}
    optional = {
        name.removeprefix("TF_VAR_")
        for name in workflow("aws")["env"]
        if name.startswith("TF_VAR_")
    } - own
    assert optional <= set(settings(environment))
    assert set(settings(environment)) <= declared()


def test_test_is_set_up_like_prod() -> None:
    differs = {k for k, v in settings("prod").items() if settings("test")[k] != v}
    assert differs == {"test_sign_in", "cloudfront_waf"}


def test_prod_has_no_shared_accounts_and_every_protection() -> None:
    prod = settings("prod")
    assert prod["test_sign_in"] is False
    assert prod["cloudfront_waf"] == "on"
    on = ("api_gateway", "malware_scanning", "log_masking", "database_app_role")
    assert all(prod[name] is True for name in on)
    assert prod["receipt_reader"] == "textract"


def test_the_script_passes_the_settings_and_what_was_vended(settings_script: ModuleType) -> None:
    found = dict(line.split("=", 1) for line in settings_script.lines("test", VENDED))
    assert found["TF_VAR_standalone"] == "false"
    assert found["TF_VAR_vpc_id"] == "vpc-0aa"
    assert json.loads(found["TF_VAR_subnet_ids"]) == ["subnet-0aa", "subnet-0bb"]
    assert found["TF_VAR_api_gateway"] == "true"


def test_the_eks_boundary_is_passed_only_when_vended(settings_script: ModuleType) -> None:
    arn = "arn:aws:iam::111111111111:policy/tcla-eks-boundary"
    without = settings_script.lines("test", VENDED)
    assert not any(line.startswith("TF_VAR_eks_permissions_boundary_arn") for line in without)
    found = settings_script.lines("test", VENDED | {"EKS_PERMISSIONS_BOUNDARY_ARN": arn})
    assert f"TF_VAR_eks_permissions_boundary_arn={arn}" in found


def test_a_missing_vended_value_stops_the_run_by_name(settings_script: ModuleType) -> None:
    with pytest.raises(SystemExit, match="VPC_ID"):
        settings_script.lines("test", VENDED | {"VPC_ID": ""})
    with pytest.raises(SystemExit, match="line break"):
        settings_script.lines("test", VENDED | {"VPC_ID": "vpc-1\nTF_VAR_test_sign_in=true"})


def test_standalone_keeps_the_repository_variables_and_is_dev_only(
    settings_script: ModuleType,
) -> None:
    assert settings_script.lines("dev", {"STANDALONE": "true"}) == ["TF_VAR_standalone=true"]
    for environment in ("test", "prod"):
        with pytest.raises(SystemExit, match="landing zone"):
            settings_script.lines(environment, {"STANDALONE": "true"})


def jobs_for(target: str) -> list[dict[str, Any]]:
    jobs = workflow("promote")["jobs"].values()
    return [job for job in jobs if job.get("with", {}).get("target") == target]


def test_prod_runs_only_behind_the_gate() -> None:
    # On in the file, held by PROJECT_NAME (unset here) and by the prod gate, which needs a
    # reviewer who can't approve their own release.
    prod = jobs_for("prod")
    assert {Path(job["uses"]).name for job in prod} == {"aws.yml", "images.yml"}
    assert all("false" not in job["if"] and "vars.PROJECT_NAME != ''" in job["if"] for job in prod)
    gate = workflow("promote")["jobs"]["prod-gate"]
    assert gate["needs"] == "exam"
    script = gate["steps"][0]["run"]
    assert "environments/prod" in script
    assert "prevent_self_review == true" in script
    assert ".can_admins_bypass == false" in script
    assert "length) > 0" in script
    # And nothing else can name it: by hand, the workflows take dev or test.
    for name in ("aws", "images"):
        # YAML reads the key `on` as true.
        by_hand = workflow(name)[True]["workflow_dispatch"]["inputs"]["target"]
        assert by_hand["options"] == ["dev", "test"]


def test_prod_waits_for_the_exam_on_test() -> None:
    jobs = workflow("promote")["jobs"]
    assert jobs["exam"]["needs"] == "test"
    assert jobs["prod-gate"]["needs"] == "exam"
    assert jobs["prod-images"]["needs"] == "prod-gate"
    assert jobs["prod"]["needs"] == "prod-images"


@pytest.mark.parametrize(
    ("name", "job"),
    [
        ("aws", "plan"),
        ("images", "build"),
        ("images", "sign"),
        ("images", "web"),
        ("promote", "test-images"),
        ("promote", "prod-gate"),
    ],
)
def test_nothing_reaches_aws_until_the_project_is_named(name: str, job: str) -> None:
    assert "vars.PROJECT_NAME != ''" in workflow(name)["jobs"][job]["if"]


def test_each_environment_has_its_own_state_and_role() -> None:
    text = (ROOT / ".github/workflows/aws.yml").read_text(encoding="utf-8")
    keys = re.findall(r'-backend-config="key=([^"]+)"', text)
    assert keys == ["$PROJECT_NAME/$TARGET/$UNIT.tfstate"] * 2
    jobs = workflow("aws")["jobs"]
    for job in ("plan", "apply"):
        # The role is the environment's own variable, so the job has to be in that environment.
        assert "inputs.target || 'dev'" in jobs[job]["environment"]


def test_the_plan_fits_the_landing_zones_rules() -> None:
    plan = workflow("aws")["jobs"]["plan"]
    # Its plan role can't write a lock, and its environments take no job from a pull request.
    script = next(step["run"] for step in plan["steps"] if step.get("name") == "Plan")
    assert "-lock=false" in script
    assert "github.event_name != 'pull_request' || vars.STANDALONE == 'true'" in plan["if"]


def test_the_exam_is_on_test_whoever_asks() -> None:
    promote = workflow("promote")
    assert promote["jobs"]["exam"]["with"]["api_url"] == "${{ vars.TEST_API_URL }}"
    assert "vars.TEST_API_URL != ''" in promote["jobs"]["test-images"]["if"]
    assert not promote[True]["workflow_dispatch"]


def test_nothing_on_aws_can_use_the_anthropic_api() -> None:
    files = [p for p in INFRA.rglob("*.tf") if ".terraform" not in p.parts]
    files += [INFRA / f"_settings/{e}.json" for e in ENVIRONMENTS]
    files += [INFRA / "bootstrap/bootstrap.yaml"]
    files += [ROOT / f".github/workflows/{n}.yml" for n in ("aws", "images", "promote", "quality")]
    files += [ROOT / "scripts/github-setup.sh", ROOT / "scripts/deploy-aws.sh"]
    refused = re.compile(r"ANTHROPIC_\w+|model_provider|GetResourceApiKey|apikeycredential", re.I)
    allowed = 'MODEL_PROVIDER = "bedrock"'
    for path in files:
        text = re.sub(r" +", " ", path.read_text(encoding="utf-8")).replace(allowed, "")
        assert not refused.search(text), path
    # Where the apps run, they're told Bedrock, and the only profiles they may call are Australia's.
    for unit in ("agent", "functions"):
        text = (INFRA / unit / "main.tf").read_text(encoding="utf-8")
        assert allowed in re.sub(r" +", " ", text)
        assert set(re.findall(r"inference-profile/(\w+)\.", text)) == {"au"}
