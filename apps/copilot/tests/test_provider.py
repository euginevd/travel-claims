"""The model switch: Bedrock when MODEL_PROVIDER=bedrock, the Anthropic API otherwise."""

import os

import anthropic
import pytest
from anthropic.lib.bedrock import AnthropicBedrock
from pydantic import ValidationError

from undercover_copilot.claude import AnthropicClaude, claude_client
from undercover_copilot.settings import Settings

BASE = {"checkpoint_database_url": "postgresql://x"}


def test_the_anthropic_api_is_the_default_and_needs_its_key() -> None:
    settings = Settings(anthropic_api_key="sk-test", anthropic_workspace_id="w", **BASE)  # pyright: ignore[reportArgumentType]
    assert isinstance(claude_client(settings), anthropic.Anthropic)
    with pytest.raises(ValidationError, match="ANTHROPIC_API_KEY"):
        Settings(**BASE)  # pyright: ignore[reportArgumentType]


def test_bedrock_needs_no_anthropic_key() -> None:
    settings = Settings(model_provider="bedrock", aws_region="ap-southeast-2", **BASE)  # pyright: ignore[reportArgumentType]
    assert isinstance(claude_client(settings), AnthropicBedrock)


def test_app_secret_fills_in_only_what_the_environment_lacks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from undercover_copilot.settings import load_app_secret  # noqa: PLC0415

    monkeypatch.setenv("APP_SECRET", "travel-claims/dev/app")
    monkeypatch.setenv("KEPT", "from-environment")
    monkeypatch.delenv("FILLED", raising=False)
    asked: list[str] = []

    def fetch(name: str) -> str:
        asked.append(name)
        return '{"KEPT": "from-secret", "FILLED": "from-secret"}'

    load_app_secret(fetch)
    assert asked == ["travel-claims/dev/app"]
    assert (os.environ["KEPT"], os.environ["FILLED"]) == ("from-environment", "from-secret")


def test_without_app_secret_nothing_is_fetched(monkeypatch: pytest.MonkeyPatch) -> None:
    from undercover_copilot.settings import load_app_secret  # noqa: PLC0415

    monkeypatch.delenv("APP_SECRET", raising=False)
    load_app_secret(lambda name: pytest.fail(f"fetched {name}"))


def test_no_guardrail_header_rides_on_claudes_calls() -> None:
    # The guardrail screens customer text only (the agent's screen), never a whole context.
    settings = Settings(
        model_provider="bedrock",
        aws_region="ap-southeast-2",
        **BASE,  # pyright: ignore[reportArgumentType]
    )
    assert "X-Amzn-Bedrock-GuardrailIdentifier" not in claude_client(settings).default_headers


def test_an_unfilled_secret_placeholder_fails_at_start() -> None:
    with pytest.raises(ValidationError, match="ANTHROPIC_API_KEY"):
        Settings(anthropic_api_key="SET-ME: a key", anthropic_workspace_id="w", **BASE)  # pyright: ignore[reportArgumentType]


def test_a_call_goes_to_the_landing_zones_profile_when_there_is_one() -> None:
    arn = "arn:aws:bedrock:ap-southeast-2:111122223333:application-inference-profile/abc123"
    settings = Settings(
        model_provider="bedrock",
        aws_region="ap-southeast-2",
        copilot_model="au.anthropic.claude-sonnet-5-5-v1:0",
        model_profiles=f"claude-sonnet-5-5={arn}",
        **BASE,  # pyright: ignore[reportArgumentType]
    )
    called: list[str] = []

    class Client:
        @property
        def messages(self) -> Client:
            return self

        def create(self, model: str, **_: object) -> None:
            called.append(model)

    claude = AnthropicClaude(settings)
    claude._client = Client()  # pyright: ignore[reportAttributeAccessIssue, reportPrivateUsage]
    claude.turn("system", [], [])
    assert called == [arn]
    with pytest.raises(ValidationError, match="MODEL_PROFILES"):
        Settings(model_provider="bedrock", model_profiles="claude-sonnet-5-5=us.x", **BASE)  # pyright: ignore[reportArgumentType]
