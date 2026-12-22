"""Signed images, deployed by a checked digest (decision 95): one workflow signs, the release check
trusts only it, every deploy runs the check first, Terraform takes only a digest, and the proof runs
the same check."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
INFRA = ROOT / "infra/aws"
SCRIPTS = ROOT / "scripts"
SIGNER = ".github/workflows/sign.yml"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def workflow(name: str) -> dict[str, Any]:
    return yaml.safe_load(read(ROOT / f".github/workflows/{name}.yml"))


def test_the_release_check_trusts_only_the_sign_workflow() -> None:
    check = read(SCRIPTS / "verify-release.sh")
    assert f'signer="{SIGNER}"' in check
    assert '--certificate-identity "https://github.com/$repo/$signer@$ref"' in check
    assert "--certificate-oidc-issuer-regexp" not in check
    assert "--certificate-identity-regexp" not in check
    assert '--certificate-github-workflow-sha "$commit"' in check
    for needed in (
        "https://slsa.dev/provenance/v1",
        "https://cyclonedx.org/bom",
        "--deny-self-hosted-runners",
    ):
        assert needed in check


@pytest.mark.parametrize(("name", "registry"), [("images", "ecr"), ("supply-chain", "ghcr")])
def test_ecr_and_the_proof_are_signed_by_the_same_workflow(name: str, registry: str) -> None:
    sign = workflow(name)["jobs"]["sign"]
    assert sign["uses"] == f"./{SIGNER}"
    assert sign["with"]["registry"] == registry


def test_signing_is_a_job_apart_from_the_build() -> None:
    jobs = workflow("images")["jobs"]
    assert jobs["sign"]["needs"] == "build"
    # The build can push, but it can't attest: only the sign job vouches for an image.
    assert "attestations" not in jobs["build"]["permissions"]
    assert set(jobs["deploy"]["needs"]) == {"build", "sign"}
    signer = workflow("sign")["jobs"]["sign"]
    steps = [step.get("run", "") for step in signer["steps"]]
    # The sign job builds nothing: it checks, signs and attests what the build pushed.
    assert not any(re.search(r"docker build\s", run) for run in steps)
    assert any("digest-$APP.txt" in run for run in steps)


def test_the_deploy_tells_the_plan_which_commit_to_ship() -> None:
    deploy = workflow("images")["jobs"]["deploy"]["steps"][0]["run"]
    assert '-f commit="$GITHUB_SHA"' in deploy
    for job in ("test", "prod"):
        assert workflow("promote")["jobs"][job]["with"]["commit"] == "${{ github.sha }}"


def test_the_plan_runs_the_release_check_before_terraform_plans() -> None:
    steps = workflow("aws")["jobs"]["plan"]["steps"]
    names = [step.get("name", step.get("run", "")) for step in steps]
    check = names.index("Release check")
    assert check < names.index("Plan")
    assert "release-digests.sh" in steps[check]["run"]
    assert '>> "$GITHUB_ENV"' in steps[check]["run"]


@pytest.mark.parametrize(
    ("unit", "apps"), [("functions", {"api", "context", "copilot"}), ("agent", {"agent"})]
)
def test_terraform_takes_only_a_checked_digest(unit: str, apps: set[str]) -> None:
    code = "\n".join(read(p) for p in (INFRA / unit).glob("*.tf"))
    assert "aws_ecr_image" not in code
    assert "most_recent" not in code
    assert 'variable "image_digests"' in code
    assert "^sha256:[0-9a-f]{64}$" in code
    listed = re.search(rf"^  {unit}\) apps=\(([^)]*)\)", read(SCRIPTS / "release-digests.sh"), re.M)
    assert listed
    assert set(listed.group(1).split()) == apps


def test_no_unit_picks_the_newest_image() -> None:
    for path in INFRA.glob("*/*.tf"):
        assert "most_recent" not in read(path), path


def test_cosign_is_pinned_and_checked() -> None:
    script = read(SCRIPTS / "install-cosign.sh")
    assert re.search(r"^version=v\d+\.\d+\.\d+$", script, re.M)
    assert len(re.findall(r"sum=[0-9a-f]{64}\b", script)) == 2
    assert "sha256sum -c" in script


def test_the_plan_role_can_pull_only_the_projects_images() -> None:
    template = read(INFRA / "bootstrap/bootstrap.yaml")
    plan = template[template.index("\n  PlanRole:") + 1 :]
    # The whole role: up to the next resource, a two-space key at the start of a line.
    nxt = re.search(r"^  \w+:$", plan[1:], re.M)
    plan = plan[: nxt.start() + 1] if nxt else plan
    pulls = plan[plan.index("- ecr:BatchGetImage") :]
    resource = re.search(r"Resource: (.*)", pulls)
    assert resource
    assert "repository/${ProjectName}/*" in resource.group(1)
    # Pulling is its only ECR right beyond reading settings: it can't push or delete.
    assert not re.search(
        r"ecr:(\*|Put|Delete|Batch(Delete|Put)|Upload|Complete|Initiate|Tag)", plan
    )


def test_the_proof_runs_on_the_image_sign_yml_signed() -> None:
    job = workflow("supply-chain")["jobs"]["prove"]
    assert set(job["needs"]) == {"build", "sign"}
    assert any("prove-release-check.sh" in step.get("run", "") for step in job["steps"])
    proof = read(SCRIPTS / "prove-release-check.sh")
    # Both halves: the whole check, and the attestation flags on their own.
    assert 'bash "$here/verify-release.sh"' in proof
    assert "gh attestation verify" in proof


def test_lifecycle_counts_only_commit_images() -> None:
    registry = read(INFRA / "registry/main.tf")
    assert re.search(r'tagStatus\s*=\s*"tagged"', registry)
    assert not re.search(r'tagStatus\s*=\s*"any"', registry)


# Linux's bash, as CI has. On Windows they skip, unless TEST_BASH names Git Bash and
# TEST_EXTRA_PATH holds jq.
BASH = os.environ.get("TEST_BASH") or ("" if sys.platform == "win32" else "bash")
EXTRA = os.environ.get("TEST_EXTRA_PATH", "")
needs_bash = pytest.mark.skipif(
    not BASH or shutil.which(BASH) is None, reason="runs the scripts with bash, as CI does"
)


def posix(path: Path | str) -> str:
    """A path as bash reads it: Git Bash on Windows reads C:\\x as /c/x."""
    text = str(path)
    if sys.platform == "win32" and text[1:2] == ":":
        return "/" + text[0].lower() + text[2:].replace("\\", "/")
    return text


def shell_path(*first: str) -> str:
    return ":".join([*first, *([EXTRA] if EXTRA else []), "/usr/bin", "/bin"])


def check(*args: str, revoked: Path | str = "/dev/null") -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - the repo's own script, fixed arguments
        [BASH, posix(SCRIPTS / "verify-release.sh"), *args],
        capture_output=True,
        text=True,
        env={"PATH": shell_path(), "REPO": "example/repo", "REVOKED_FILE": posix(revoked)},
        check=False,
    )


@needs_bash
def test_a_tag_is_denied_before_any_signature_is_read() -> None:
    result = check("registry.example/app:latest", "a" * 40)
    assert result.returncode == 1
    assert "not pinned by digest" in result.stdout


@needs_bash
@pytest.mark.parametrize(
    "args",
    [
        (),
        ("registry.example/app@sha256:" + "a" * 64,),
        ("registry.example/app@sha256:" + "a" * 64, "main"),
        ("registry.example/app@sha256:" + "a" * 64, "a" * 40, "main"),
    ],
    ids=["nothing", "no-commit", "short-commit", "bad-ref"],
)
def test_a_malformed_request_is_refused(args: tuple[str, ...]) -> None:
    assert check(*args).returncode == 2


@needs_bash
def test_a_revoked_digest_is_denied_before_any_signature_is_read(tmp_path: Path) -> None:
    digest = "sha256:" + "b" * 64
    revoked = tmp_path / "revoked.txt"
    revoked.write_text(f"{digest} signed while the signer was compromised\n", encoding="utf-8")
    result = check(f"registry.example/app@{digest}", "a" * 40, revoked=revoked)
    assert result.returncode == 1
    assert "revoked: signed while the signer was compromised" in result.stdout


def test_the_revoked_list_holds_only_digests_and_reasons() -> None:
    for line in read(ROOT / ".github/revoked-digests.txt").splitlines():
        if line and not line.startswith("#"):
            assert re.match(r"^sha256:[0-9a-f]{64} \S", line), line


def stub(folder: Path, name: str, body: str) -> None:
    path = folder / name
    path.write_text("#!/usr/bin/env bash\n" + body + "\n", encoding="utf-8", newline="\n")
    path.chmod(0o755)


def release(
    tmp_path: Path, commit: str = "", passing: tuple[str, ...] = ()
) -> subprocess.CompletedProcess[str]:
    """release-digests.sh for the functions unit, with ECR and the release check stubbed."""
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    images = {
        "imageDetails": [
            {
                "imageDigest": "sha256:" + "1" * 64,
                "imageTags": ["a" * 40],
                "imagePushedAt": "2026-12-20",
            },
            {
                "imageDigest": "sha256:" + "2" * 64,
                "imageTags": ["b" * 40],
                "imagePushedAt": "2026-12-21",
            },
            {
                "imageDigest": "sha256:" + "3" * 64,
                "imageTags": ["latest"],
                "imagePushedAt": "2026-12-22",
            },
        ]
    }
    (tmp_path / "images.json").write_text(json.dumps(images), encoding="utf-8")
    listing = posix(tmp_path / "images.json")
    stub(
        bin_,
        "aws",
        'case "$1 $2" in "sts get-caller-identity") echo 111122223333 ;; '
        f'"ecr get-login-password") echo x ;; "ecr describe-images") cat "{listing}" ;; esac',
    )
    stub(bin_, "docker", "cat > /dev/null")
    patterns = "|".join(f"*@{digest}" for digest in passing) or "none"
    stub(bin_, "verify", f'case "$1" in {patterns}) echo ALLOW ;; *) echo DENY; exit 1 ;; esac')
    return subprocess.run(  # noqa: S603 - the repo's own script, fixed arguments
        [BASH, posix(SCRIPTS / "release-digests.sh"), "functions", commit],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env={
            "PATH": shell_path(posix(bin_)),
            "PROJECT_NAME": "tcla",
            "VERIFY": posix(bin_ / "verify"),
        },
        check=False,
    )


@needs_bash
def test_the_newest_image_that_passes_is_the_one_deployed(tmp_path: Path) -> None:
    newer, older = "sha256:" + "2" * 64, "sha256:" + "1" * 64
    result = release(tmp_path, passing=(newer, older))
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        f'TF_VAR_image_digests={{"api":"{newer}","context":"{newer}","copilot":"{newer}"}}'
    ]
    checked = json.loads((tmp_path / "release-checked.json").read_text(encoding="utf-8"))
    assert [c["commit"] for c in checked] == ["b" * 40] * 3


@needs_bash
def test_an_image_that_fails_is_skipped_not_deployed(tmp_path: Path) -> None:
    older = "sha256:" + "1" * 64
    result = release(tmp_path, passing=(older,))
    assert result.returncode == 0, result.stderr
    assert older in result.stdout
    assert "sha256:" + "2" * 64 not in result.stdout
    assert "failed the release check" in result.stderr


@needs_bash
def test_a_named_commit_deploys_only_its_own_image(tmp_path: Path) -> None:
    # The older image would pass, but it isn't the commit asked for.
    result = release(tmp_path, commit="b" * 40, passing=("sha256:" + "1" * 64,))
    assert result.returncode == 1
    assert result.stdout == ""
    assert "No image in tcla/api passes the release check" in result.stderr


@needs_bash
def test_nothing_passing_means_nothing_deploys(tmp_path: Path) -> None:
    result = release(tmp_path)
    assert result.returncode == 1
    assert result.stdout == ""


@needs_bash
def test_a_destroy_needs_no_image(tmp_path: Path) -> None:
    result = subprocess.run(  # noqa: S603 - the repo's own script, fixed arguments
        [BASH, posix(SCRIPTS / "release-digests.sh"), "agent"],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env={"PATH": shell_path(), "ACTION": "destroy"},
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == f'TF_VAR_image_digests={{"agent":"sha256:{"0" * 64}"}}\n'
