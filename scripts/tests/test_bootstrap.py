"""The bootstrap's roles fit the Terraform: they grant no AWS service the units don't use, and the
boundary covers what the units give their own roles (decision 90)."""

import json
import re
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

import pytest
import yaml

INFRA = Path(__file__).resolve().parents[2] / "infra/aws"
UNITS = [p for p in INFRA.glob("*/*.tf") if p.parent.name != "bootstrap"]

# The IAM service each kind of Terraform resource needs, longest prefix first.
SERVICES = {
    "awscc_": "cloudformation",
    "aws_acm": "acm",
    "aws_api_gateway": "apigateway",
    "aws_bedrockagentcore": "bedrock-agentcore",
    "aws_bedrock": "bedrock",
    "aws_cloudfront": "cloudfront",
    "aws_cloudwatch_log": "logs",
    "aws_cloudwatch_metric": "cloudwatch",
    "aws_cognito": "cognito-idp",
    "aws_dsql": "dsql",
    "aws_dynamodb": "dynamodb",
    "aws_ecr": "ecr",
    "aws_eks": "eks",
    "aws_guardduty_malware": "guardduty",
    "aws_iam": "iam",
    "aws_lambda": "lambda",
    "aws_route53": "route53",
    "aws_s3vectors": "s3vectors",
    "aws_s3": "s3",
    "aws_security_group": "ec2",
    "aws_sns": "sns",
    "aws_ssm": "ssm",
    "aws_vpc": "ec2",
    "aws_wafv2": "wafv2",
}
# Used, with no Terraform resource of their own: AgentCore Identity keeps its providers' secrets
# in Secrets Manager, and the platform's key encrypts data through the services above.
INDIRECT = {"kms", "secretsmanager"}


class Loader(yaml.SafeLoader):
    """Reads CloudFormation's short functions (!Sub, !If) as the value they're given."""


def _function(loader: yaml.SafeLoader, _: str, node: yaml.Node) -> Any:
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node, deep=True)
    return loader.construct_mapping(node, deep=True)  # type: ignore[arg-type]


Loader.add_multi_constructor("!", _function)
TEMPLATE = (INFRA / "bootstrap/bootstrap.yaml").read_text(encoding="utf-8")
RESOURCES: dict[str, Any] = yaml.load(TEMPLATE, Loader)["Resources"]  # noqa: S506 - a SafeLoader


def listed(value: str | list[str]) -> list[str]:
    return value if isinstance(value, list) else [value]


def statements(*names: str) -> list[dict[str, Any]]:
    """Every Allow in these policies and roles, an !If's own statement included."""
    found: list[Any] = []
    for name in names:
        made = RESOURCES[name]["Properties"]
        for policy in made.get("Policies", [{"PolicyDocument": made.get("PolicyDocument")}]):
            found += policy["PolicyDocument"]["Statement"]
    flat = [s[1] if isinstance(s, list) else s for s in found]
    return [s for s in flat if s["Effect"] == "Allow"]


DEPLOY = ("DeployRole", *(n for n in RESOURCES if re.fullmatch(r"Deploy\w+Policy", n)))


def granted(*names: str) -> set[str]:
    return {action for s in statements(*names) for action in listed(s["Action"])}


def terraform() -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in UNITS)


def used() -> set[str]:
    kinds = set(re.findall(r'^(?:resource|data) "(aws\w*)"', terraform(), re.M))
    return {
        service
        for kind in kinds
        for prefix, service in SERVICES.items()
        if kind.startswith(prefix)
        and prefix == max((p for p in SERVICES if kind.startswith(p)), key=len)
    }


@pytest.mark.parametrize("role", [DEPLOY, ("PlanRole",)], ids=["deploy", "plan"])
def test_a_role_grants_no_service_the_units_dont_use(role: tuple[str, ...]) -> None:
    services = {action.split(":")[0] for action in granted(*role)}
    assert services - used() - INDIRECT == set()


def test_the_deploy_role_covers_every_service_the_units_use() -> None:
    services = {action.split(":")[0] for action in granted(*DEPLOY)}
    assert used() - services == set()


def test_the_deploy_role_stays_out_of_what_the_platform_owns() -> None:
    guardduty = {a for a in granted(*DEPLOY) if a.startswith("guardduty:")}
    assert [a for a in guardduty if not re.search(r"MalwareProtectionPlan|[Tt]ag", a)] == []
    for s in statements(*DEPLOY):
        for resource in listed(s["Resource"]):
            if "parameter/platform" in resource:
                assert listed(s["Action"]) == ["ssm:GetParameter"]
        if "route53:ChangeResourceRecordSets" in listed(s["Action"]):
            assert "hostedzone/${HostedZoneId}" in s["Resource"]


def test_the_deploy_role_reaches_only_its_own_folder_of_the_state_bucket() -> None:
    for s in statements(*DEPLOY):
        if not any(a.startswith("s3:") for a in listed(s["Action"])):
            continue
        for resource in listed(s["Resource"]):
            everything = resource.split(":::")[-1]
            assert not fnmatchcase("${ProjectName}-tfstate-1", everything), resource
            if "StateBucket.Arn}/" in resource:
                assert resource.endswith("/${ProjectName}/*")


def test_the_plan_role_reads_no_tokens_sessions_or_memory() -> None:
    private = [
        "bedrock-agentcore:GetWorkloadAccessToken",
        "bedrock-agentcore:GetResourceApiKey",
        "bedrock-agentcore:GetResourceOauth2Token",
        "bedrock-agentcore:GetEvent",
        "bedrock-agentcore:GetMemoryRecord",
        "bedrock-agentcore:ListEvents",
        "bedrock-agentcore:ListMemoryRecords",
        "bedrock-agentcore:ListSessions",
        "secretsmanager:GetSecretValue",
        "dynamodb:GetItem",
        "kms:Decrypt",
    ]
    plan = granted("PlanRole")
    assert [a for a in private if any(fnmatchcase(a, g) for g in plan)] == []


def test_the_boundary_covers_what_the_units_give_their_roles() -> None:
    # In the units, but not granted to a role they make: bucket and topic policies, trust policies
    # and the names of condition keys.
    elsewhere = {"s3:*", "s3:DeleteObjectVersion", "s3:PutLifecycleConfiguration"}
    elsewhere |= {"sns:Publish", "sts:AssumeRole", "sts:TagSession"}
    keys = {"kms:ViaService", "cloudwatch:namespace", "events:ManagedBy", "s3:if-none-match"}
    named = set(re.findall(r'"([a-z][a-z0-9-]+:[A-Za-z0-9*-]+)"', terraform()))
    # Not actions: claim and attribute prefixes, and the cluster's break-glass group (undercover:).
    actions = {a for a in named if not re.match(r"(aws|cognito|custom|undercover):", a)}
    actions -= elsewhere | keys
    boundary = granted("ProjectBoundary")
    assert {a for a in actions if not any(fnmatchcase(a, g) for g in boundary)} == set()


@pytest.mark.parametrize(
    ("kind", "action"),
    [
        ("audit", "s3:GetObject"),
        ("audit", "s3:PutObject"),
        ("knowledge", "s3:GetObject"),
        ("receipts", "s3:GetObject"),
        ("receipts", "s3:PutObject"),
    ],
)
def test_the_boundary_reaches_each_bucket_by_the_name_the_units_give_it(
    kind: str, action: str
) -> None:
    (name,) = re.findall(
        rf'^\s+bucket\s+= "(\$\{{var\.project\}}-{kind}-[^"]+)"', terraform(), re.M
    )
    made = name.replace("${var.project}", "${ProjectName}")
    reached = [
        resource.split(":::")[-1]
        for s in statements("ProjectBoundary")
        if any(fnmatchcase(action, g) for g in listed(s["Action"]))
        for resource in listed(s["Resource"])
    ]
    assert any(fnmatchcase(f"{made}/seals/1.json", r) for r in reached), reached


EKS_MANAGED = {
    "AmazonEKSClusterPolicy",
    "AmazonEKSComputePolicy",
    "AmazonEKSBlockStoragePolicy",
    "AmazonEKSLoadBalancingPolicy",
    "AmazonEKSNetworkingPolicy",
    "AmazonEKSWorkerNodeMinimalPolicy",
    "AmazonEC2ContainerRegistryPullOnly",
}


def test_managed_policies_go_only_on_the_eks_roles_and_only_by_name() -> None:
    attaching = [s for s in statements(*DEPLOY) if "iam:AttachRolePolicy" in listed(s["Action"])]
    assert len(attaching) == 1
    (statement,) = attaching
    assert all(r.endswith(("-eks-cluster", "-eks-node")) for r in listed(statement["Resource"]))
    allowed = {
        arn.rsplit("/", 1)[-1] for arn in statement["Condition"]["ArnEquals"]["iam:PolicyARN"]
    }
    assert allowed == EKS_MANAGED
    assert statement["Condition"]["StringEquals"]["iam:PermissionsBoundary"] == "EksBoundary"
    attached = set(
        re.findall(r'"(Amazon[A-Za-z0-9]+Policy|AmazonEC2ContainerRegistryPullOnly)"', terraform())
    )
    assert attached <= EKS_MANAGED


def test_the_eks_boundary_reaches_iam_only_for_its_own_profiles_and_nodes() -> None:
    for statement in statements("EksBoundary"):
        actions = listed(statement["Action"])
        if any(a.startswith("iam:") for a in actions):
            resources = listed(statement["Resource"])
            assert all(
                r.endswith(("instance-profile/eks*", "-eks-node", "aws-service-role/*"))
                for r in resources
            ), resources
        else:
            assert not any(
                a == "*" or a.startswith(("iam:", "sts:", "s3:", "secretsmanager:", "bedrock"))
                for a in actions
            )


def test_the_boundaries_fit_iams_size_limit() -> None:
    for name in ("ProjectBoundary", "EksBoundary"):
        document = RESOURCES[name]["Properties"]["PolicyDocument"]
        assert len(json.dumps(document, separators=(",", ":"))) < 6144, name
