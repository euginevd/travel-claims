"""The app on Kubernetes (decision 97): every service hardened as the namespace's admission rules
require, images only by digest after the release check, signatures from sign.yml alone, policies
apart from the app, and the kind workflow proving it end to end."""

import re
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
K8S = ROOT / "deploy/k8s"
APPS = ["api", "context", "agent", "copilot", "portal", "dashboard", "console", "home"]
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def docs(path: Path) -> list[dict[str, Any]]:
    return [d for d in yaml.safe_load_all(read(path)) if d]


def base() -> list[dict[str, Any]]:
    kustomization = yaml.safe_load(read(K8S / "app/kustomization.yaml"))
    return [d for name in kustomization["resources"] for d in docs(K8S / "app" / name)]


def workloads() -> list[dict[str, Any]]:
    return [d for d in base() if d["kind"] in {"Deployment", "StatefulSet"}]


def policies() -> dict[str, dict[str, Any]]:
    """The admission policies by name; their bindings, which share the names, are in bindings()."""
    found = docs(K8S / "policies/admission.yaml")
    return {d["metadata"]["name"]: d for d in found if d["kind"] == "ValidatingAdmissionPolicy"}


def bindings() -> dict[str, dict[str, Any]]:
    found = docs(K8S / "policies/admission.yaml")
    return {
        d["spec"]["policyName"]: d for d in found if d["kind"] == "ValidatingAdmissionPolicyBinding"
    }


def kyverno() -> dict[str, Any]:
    return docs(K8S / "policies/signed-images.yaml")[0]


def workflow() -> dict[str, Any]:
    return yaml.safe_load(read(ROOT / ".github/workflows/kubernetes.yml"))


def compose() -> dict[str, Any]:
    return yaml.safe_load(read(ROOT / "docker-compose.yml"))


def test_every_service_runs_on_kubernetes() -> None:
    # Compose groups the same nine into three containers (decision 104); here each has its own pod.
    names = {w["metadata"]["name"] for w in workloads()}
    assert names == {*APPS, "postgres"}


@pytest.mark.parametrize("workload", workloads(), ids=lambda w: w["metadata"]["name"])
def test_every_workload_meets_the_namespace_rules(workload: dict[str, Any]) -> None:
    pod = workload["spec"]["template"]["spec"]
    # Stated, so Argo CD's self-heal has a value to put back.
    assert workload["spec"]["replicas"] == 1
    assert pod["automountServiceAccountToken"] is False
    assert pod["securityContext"]["runAsNonRoot"] is True
    assert pod["securityContext"]["seccompProfile"] == {"type": "RuntimeDefault"}
    for container in pod["containers"] + pod.get("initContainers", []):
        context = container["securityContext"]
        assert context["readOnlyRootFilesystem"] is True
        assert context["allowPrivilegeEscalation"] is False
        assert context["capabilities"]["drop"] == ["ALL"]
        assert "memory" in container["resources"]["limits"]
        assert {"cpu", "memory"} <= set(container["resources"]["requests"])
        assert container.get("readinessProbe"), container["name"]


def test_images_are_placeholders_or_the_pinned_database() -> None:
    database = compose()["services"]["db"]["image"]
    pinned = policies()["undercover-images"]["spec"]["variables"][1]["expression"]
    for workload in workloads():
        for container in workload["spec"]["template"]["spec"]["containers"]:
            name = workload["metadata"]["name"]
            if name == "postgres":
                # The same image docker-compose.yml runs, and the one the admission rule allows.
                assert container["image"] == database
                assert f"'{database}'" in pinned
            else:
                # No tag and no digest: only the release step can make it runnable.
                assert container["image"] == f"undercover/{name}"


def test_the_kind_overlay_names_every_app_without_a_digest() -> None:
    overlay = yaml.safe_load(read(K8S / "kind/app/kustomization.yaml"))
    images = {i["name"]: i for i in overlay["images"]}
    assert set(images) == {f"undercover/{app}" for app in APPS}
    for app in APPS:
        image = images[f"undercover/{app}"]
        assert image["newName"] == f"ghcr.io/euginevd/travel-claims/k8s/{app}"
        assert "digest" not in image
        assert "newTag" not in image


def test_secrets_stay_out_of_git() -> None:
    kinds = {d["kind"] for d in base()} | {
        d["kind"] for p in (K8S / "policies").glob("*.yaml") for d in docs(p)
    }
    assert "Secret" not in kinds
    project = docs(ROOT / "deploy/argocd/projects/projects.yaml")
    app = next(p for p in project if p["metadata"]["name"] == "undercover")
    assert "Secret" not in {k["kind"] for k in app["spec"]["namespaceResourceWhitelist"]}


def test_kyverno_trusts_only_sign_yml_on_main() -> None:
    policy = kyverno()["spec"]
    identity = policy["attestors"][0]["cosign"]["keyless"]["identities"][0]
    assert identity["issuer"] == "https://token.actions.githubusercontent.com"
    pattern = re.compile(identity["subjectRegExp"])
    signer = "https://github.com/euginevd/travel-claims/.github/workflows/sign.yml"
    assert pattern.match(f"{signer}@refs/heads/main")
    for refused in (
        f"{signer}@refs/heads/feature",
        f"{signer}@refs/pull/1/merge",
        "https://github.com/euginevd/travel-claims/.github/workflows/supply-chain.yml@refs/heads/main",
        "https://github.com/someone/travel-claims/.github/workflows/sign.yml@refs/heads/main",
    ):
        assert not pattern.match(refused), refused
    assert policy["validationActions"] == ["Deny"]
    assert policy["failurePolicy"] == "Fail"
    assert policy["validationConfigurations"]["verifyDigest"] is True
    assert {a["intoto"]["type"] for a in policy["attestations"]} == {
        "https://slsa.dev/provenance/v1",
        "https://cyclonedx.org/bom",
    }
    expressions = " ".join(v["expression"] for v in policy["validations"])
    for name in ("verifyImageSignatures", "attestations.provenance", "attestations.sbom"):
        assert name in expressions


def test_kind_also_trusts_pull_requests_and_nothing_else() -> None:
    overlay = yaml.safe_load(read(K8S / "kind/policies/kustomization.yaml"))
    (patch,) = yaml.safe_load(overlay["patches"][0]["patch"])
    assert patch["path"].endswith("/subjectRegExp")
    pattern = re.compile(patch["value"])
    signer = "https://github.com/euginevd/travel-claims/.github/workflows/sign.yml"
    assert pattern.match(f"{signer}@refs/heads/main")
    assert pattern.match(f"{signer}@refs/pull/213/merge")
    assert not pattern.match(f"{signer}@refs/heads/feature")
    assert not pattern.match(f"{signer}@refs/pull/213/head")


def test_the_registry_is_the_same_in_every_rule() -> None:
    pattern = "^ghcr[.]io/euginevd/travel-claims/k8s/"
    images = policies()["undercover-images"]["spec"]["variables"][0]["expression"]
    assert images == f"'{pattern}'"
    policy = kyverno()["spec"]
    assert policy["matchImageReferences"] == [{"glob": "ghcr.io/euginevd/travel-claims/k8s/*"}]
    assert f"matches('{pattern}')" in policy["variables"][0]["expression"]
    # Escapes CEL would reject (a backslash before a dot) are kept out by writing [.] instead.
    assert "\\" not in images
    assert "\\" not in policy["variables"][0]["expression"]


def test_every_admission_policy_is_bound_to_deny_in_the_namespace() -> None:
    found, bound = policies(), bindings()
    assert set(found) == {
        "undercover-images",
        "undercover-hardening",
        "undercover-gitops-only",
        "undercover-applications",
    }
    assert set(bound) == set(found)
    for name, policy in found.items():
        assert policy["spec"]["failurePolicy"] == "Fail"
        binding = bound[name]
        assert binding["spec"]["validationActions"] == ["Deny"]
        selector = binding["spec"]["matchResources"]["namespaceSelector"]
        where = "argocd" if name == "undercover-applications" else "undercover"
        assert selector == {"matchLabels": {"kubernetes.io/metadata.name": where}}


def test_only_argo_cd_and_break_glass_change_the_namespace_by_hand() -> None:
    allowed = policies()["undercover-gitops-only"]["spec"]["variables"][3]["expression"]
    assert "system:serviceaccount:argocd:argocd-application-controller" in allowed
    assert "undercover:break-glass" in allowed
    # Not Argo CD's API server, whose UI could change things outside Git, nor every cluster admin.
    assert "argocd-server" not in allowed
    assert "system:masters" not in allowed


def test_admission_refuses_the_digests_the_release_check_revokes() -> None:
    lines = read(ROOT / ".github/revoked-digests.txt").splitlines()
    revoked = sorted(line.split()[0] for line in lines if line.strip() and not line.startswith("#"))
    expression = policies()["undercover-images"]["spec"]["variables"][2]
    assert expression["name"] == "revoked"
    assert sorted(yaml.safe_load(expression["expression"])) == revoked


def test_gitops_only_covers_every_kind() -> None:
    (rule,) = policies()["undercover-gitops-only"]["spec"]["matchConstraints"]["resourceRules"]
    assert rule["apiGroups"] == ["*"]
    assert "*" in rule["resources"]
    # Cluster-wide kinds ignore the binding's namespace selector: without this, "*" blocks the
    # API server itself.
    assert rule["scope"] == "Namespaced"
    allowed = policies()["undercover-gitops-only"]["spec"]["variables"][3]["expression"]
    # Kubernetes' controllers by name, never every service account in kube-system.
    assert "startsWith('system:serviceaccount:kube-system:')" not in allowed


def test_applications_are_held_to_git() -> None:
    policy = policies()["undercover-applications"]["spec"]
    rules = " ".join(v["expression"] for v in policy["validations"])
    for needed in (
        "targetRevision == 'main'",
        "has(variables.source.kustomize.patches)",
        "@sha256:",
    ):
        assert needed in rules
    assert bindings()["undercover-applications"]["spec"]["matchResources"]["namespaceSelector"] == {
        "matchLabels": {"kubernetes.io/metadata.name": "argocd"}
    }


def test_the_namespace_enforces_pod_security_restricted() -> None:
    (namespace,) = docs(K8S / "policies/namespace.yaml")
    assert namespace["metadata"]["labels"]["pod-security.kubernetes.io/enforce"] == "restricted"


def test_the_app_project_cant_touch_its_own_rules() -> None:
    projects = {
        p["metadata"]["name"]: p for p in docs(ROOT / "deploy/argocd/projects/projects.yaml")
    }
    app = projects["undercover"]["spec"]
    assert app["clusterResourceWhitelist"] == []
    kinds = {k["kind"] for k in app["namespaceResourceWhitelist"]}
    assert not kinds & {"Namespace", "RoleBinding", "Role", "Secret"}
    platform = {k["kind"] for k in projects["platform"]["spec"]["clusterResourceWhitelist"]}
    assert {"Namespace", "ValidatingAdmissionPolicy", "ImageValidatingPolicy"} <= platform


def test_argo_cd_prunes_and_self_heals() -> None:
    for where in ("kind", "eks"):
        for app in docs(ROOT / f"deploy/argocd/{where}/applications.yaml"):
            assert app["spec"]["syncPolicy"]["automated"] == {"prune": True, "selfHeal": True}


def test_pinned_downloads_carry_sums() -> None:
    kind = read(ROOT / "scripts/install-kind.sh")
    assert re.search(r"sum=[0-9a-f]{64}", kind)
    cluster = read(ROOT / "scripts/cluster-platform.sh")
    for name in ("kyverno_sum", "argocd_sum"):
        match = re.search(rf"^{name}=(\S+)$", cluster, re.MULTILINE)
        assert match
        assert SHA256.match(match.group(1))
    config = yaml.safe_load(read(K8S / "kind/cluster.yaml"))
    assert re.search(r"@sha256:[0-9a-f]{64}$", config["nodes"][0]["image"])


def test_the_workflow_builds_signs_and_releases_every_app() -> None:
    jobs = workflow()["jobs"]
    assert jobs["build"]["strategy"]["matrix"]["app"] == APPS
    assert jobs["sign"]["strategy"]["matrix"]["app"] == APPS
    assert jobs["sign"]["uses"] == "./.github/workflows/sign.yml"
    assert jobs["sign"]["with"]["path"] == "k8s/"
    assert "attestations" not in jobs["build"]["permissions"]
    assert set(jobs["cluster"]["needs"]) == {"sign", "fixtures"}
    release = read(ROOT / "scripts/k8s-release.sh")
    assert 'known=" ' + " ".join(APPS) + ' "' in release
    assert "verify-release.sh" in release


def test_the_cluster_job_runs_the_tests_and_the_proof() -> None:
    steps = workflow()["jobs"]["cluster"]["steps"]
    runs = "\n".join(s.get("run", "") for s in steps)
    assert "k8s-release.sh" in runs
    assert "--grep-invert '@model|@agent-api'" in runs  # kind publishes no api port
    assert "prove-k8s.sh --ready" in runs
    assert 'prove-k8s.sh "$signed"' in runs
    # The policies are in force before the app is synced.
    assert runs.index("undercover-policies") < runs.index("prove-k8s.sh --ready")
    assert runs.index("prove-k8s.sh --ready") < runs.index('.metadata.name == "undercover"')


def test_forks_build_nothing() -> None:
    jobs = workflow()["jobs"]
    for name in ("build", "fixtures"):
        assert "head.repo.full_name == github.repository" in jobs[name]["if"]


EKS_APP = K8S / "eks/app"
AWS_CALLERS = {"api", "agent", "copilot"}


def test_eks_runs_the_backend_and_leaves_the_web_apps_on_cloudfront() -> None:
    overlay = yaml.safe_load(read(EKS_APP / "kustomization.yaml"))
    assert overlay["resources"][0] == "../../app"
    deleted = {
        (p["target"]["kind"], p["target"]["name"])
        for p in overlay["patches"]
        if "$patch: delete" in p["patch"]
    }
    assert deleted == {
        ("Deployment", "portal|dashboard|console|home"),
        ("Service", "portal|dashboard|console|home"),
        ("NetworkPolicy", "web"),
    }
    assert "images" not in overlay


def test_each_aws_caller_runs_as_the_account_its_pod_identity_role_trusts() -> None:
    overlay = yaml.safe_load(read(EKS_APP / "kustomization.yaml"))
    patched = {p["target"]["name"]: p["patch"] for p in overlay["patches"]}
    accounts = {d["metadata"]["name"]: d for d in docs(EKS_APP / "service-accounts.yaml")}
    assert set(accounts) == AWS_CALLERS
    for name in AWS_CALLERS:
        assert accounts[name]["automountServiceAccountToken"] is False
        assert f"value: {name} }}" in patched[name]
        assert f"/tcla/dev/k8s/{name}" in patched[name]
    terraform = read(ROOT / "infra/aws/kubernetes/main.tf")
    assert 'toset(["api", "agent", "copilot"])' in terraform
    assert re.search(r'"aws:RequestTag/kubernetes-namespace"\s+= "undercover"', terraform)
    assert re.search(r'"aws:RequestTag/kubernetes-service-account"\s+= each.key', terraform)
    assert 'name  = "/${var.project}/${var.environment}/k8s/${each.key}"' in terraform


def test_eks_reaches_aws_only_by_the_node_agent_and_private_addresses() -> None:
    (policy,) = docs(EKS_APP / "aws.yaml")
    selector = policy["spec"]["podSelector"]["matchExpressions"][0]
    assert set(selector["values"]) == AWS_CALLERS
    blocks = [to["ipBlock"]["cidr"] for rule in policy["spec"]["egress"] for to in rule["to"]]
    assert blocks == ["169.254.170.23/32", "10.0.0.0/8"]


def test_eks_volumes_are_encrypted() -> None:
    storage = {d["kind"]: d for d in docs(K8S / "eks/policies/storage.yaml")}
    klass = storage["StorageClass"]
    assert klass["provisioner"] == "ebs.csi.eks.amazonaws.com"
    assert klass["parameters"] == {"type": "gp3", "encrypted": "true"}
    assert klass["metadata"]["annotations"]["storageclass.kubernetes.io/is-default-class"] == "true"
    assert set(storage) == {"StorageClass"}


def test_eks_network_policy_switch_stays_out_of_argo_cd() -> None:
    (switch,) = docs(K8S / "eks/cluster/network-policy.yaml")
    assert switch["metadata"] == {"name": "amazon-vpc-cni", "namespace": "kube-system"}
    assert switch["data"] == {"enable-network-policy-controller": "true"}
    projects = read(ROOT / "deploy/argocd/projects/projects.yaml")
    assert "kube-system" not in projects


def test_argo_cd_on_eks_syncs_the_backend_by_digest_only() -> None:
    apps = {
        a["metadata"]["name"]: a["spec"] for a in docs(ROOT / "deploy/argocd/eks/applications.yaml")
    }
    assert apps["undercover"]["project"] == "undercover"
    assert apps["undercover"]["source"]["path"] == "deploy/k8s/eks/app"
    assert apps["undercover"]["source"]["kustomize"] == {"images": []}
    assert apps["undercover-policies"]["source"]["path"] == "deploy/k8s/eks/policies"
    projects = {
        p["metadata"]["name"]: p for p in docs(ROOT / "deploy/argocd/projects/projects.yaml")
    }
    kinds = {k["kind"] for k in projects["undercover"]["spec"]["namespaceResourceWhitelist"]}
    assert "ServiceAccount" in kinds


def test_the_release_step_takes_only_known_apps() -> None:
    release = read(ROOT / "scripts/k8s-release.sh")
    assert 'read -ra apps <<< "${APPS:-$known}"' in release
    assert "No app called" in release
