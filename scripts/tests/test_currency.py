"""Amounts are in Australian dollars, at one fixed rate (decision 92)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_the_agent_the_copilot_and_the_api_use_the_same_rate() -> None:
    rates = {
        path: re.findall(r"^AUD_PER_USD = ([\d.]+)$", path.read_text(encoding="utf-8"), re.M)
        for path in ROOT.glob("apps/*/src/*/*.py")
    }
    found = {path.relative_to(ROOT).parts[1]: rate for path, rate in rates.items() if rate}
    assert set(found) == {"agent", "copilot", "api"}
    assert len({value for rate in found.values() for value in rate}) == 1


def test_no_amount_a_person_sees_is_in_us_dollars() -> None:
    shown = [p for p in ROOT.glob("apps/*/src/**/*.ts*") if "generated" not in p.name]
    shown += [*ROOT.glob("data/**/*.json"), *ROOT.glob("apps/context/**/*.md")]
    shown += [*ROOT.glob("apps/home/**/*.html"), *ROOT.glob("apps/home/**/*.vtt")]
    assert shown
    for path in shown:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"US dollar|(?<![A\\\u2011])\$\d|\bUSD\b", text), path.relative_to(
            ROOT
        )
