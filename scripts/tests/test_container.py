"""The app container's start-up: each service gets its own user and only its own settings."""

import importlib.util
import pathlib
import re
import sys
from types import ModuleType

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def start() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "container_start", ROOT / "deploy/container/app/start.py"
    )
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["container_start"] = module
    spec.loader.exec_module(module)
    return module


def test_each_service_runs_as_its_own_user_and_never_root(start: ModuleType) -> None:
    uids = [s.uid for group in start.GROUPS for s in group]
    assert len(set(uids)) == 4
    assert 0 not in uids


def test_a_service_sees_only_its_own_settings(start: ModuleType) -> None:
    given = {"PATH": "/bin", "DATABASE_URL": "d", "UNDERCOVER_API_KEY": "k", "SOMETHING_ELSE": "s"}
    assert set(start.environment(start.COPILOT, given)) == {"PATH", "HOME"}
    assert "UNDERCOVER_API_KEY" in start.environment(start.AGENT, given)
    assert "DATABASE_URL" not in start.environment(start.AGENT, given)
    assert "UNDERCOVER_API_KEY" not in start.environment(start.CONTEXT, given)
    assert start.environment(start.API, given)["DATABASE_URL"] == "d"


def test_every_setting_compose_passes_reaches_a_service(start: ModuleType) -> None:
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    app = compose[compose.index("\n  app:\n") : compose.index("\n  db:\n")]
    passed = set(re.findall(r"^      ([A-Z_]+):", app, re.M))
    known = {*start.SHARED} | {n for group in start.GROUPS for s in group for n in s.settings}
    assert passed
    assert passed <= known
