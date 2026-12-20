"""Keeps the test, exam and red-team counts in README.md in step with the repo.

uv run python scripts/readme-counts.py          # fails if README.md is out of date
uv run python scripts/readme-counts.py --write  # updates README.md

scripts/tests/test_readme_counts.py runs the check on every pull request.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
WEB_APPS = ("dashboard", "console", "portal")


def python_tests() -> int:
    out = subprocess.run(  # noqa: S603
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "--no-cov",
            "-p",
            "no:cacheprovider",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    found = re.search(r"^(\d+) tests? collected", out, re.M)
    if not found:
        sys.exit(f"pytest found no tests:\n{out[-500:]}")
    return int(found.group(1))


def web_tests() -> int:
    """Vitest cases in the web apps, counted from source: each it( or test( call, and each row
    of an it.each([...]) or test.each([...]) table written one row to a line."""
    call = re.compile(r"^\s*(?:it|test)\(", re.M)
    table = re.compile(r"^\s*(?:it|test)\.each\(\[\n(.*?)^\s*\]\)", re.M | re.S)
    total = 0
    for app in WEB_APPS:
        for path in (ROOT / "apps" / app).rglob("*.test.ts*"):
            if "node_modules" not in path.parts:
                source = path.read_text(encoding="utf-8")
                total += len(call.findall(source))
                for rows in table.findall(source):
                    total += len(re.findall(r"^\s*[\[{]", rows, re.M))
    return total


def counts(py: int | None = None) -> dict[str, int]:
    attacks = json.loads((ROOT / "data/redteam/attacks.json").read_text(encoding="utf-8"))
    report = (ROOT / "docs/redteam-report.md").read_text(encoding="utf-8")
    held = re.search(r"\*\*(\d+) of (\d+) attacks held\*\*", report)
    if not held:
        sys.exit("docs/redteam-report.md has no 'N of M attacks held' line")
    floors = json.loads((ROOT / "data/evals/gate.json").read_text(encoding="utf-8"))["floors"]
    return {
        "py": python_tests() if py is None else py,
        "web": web_tests(),
        "attacks": len(attacks["attacks"]),
        "held": int(held.group(1)),
        "run": int(held.group(2)),
        "exam": len(json.loads((ROOT / "data/evals/decisions.json").read_text(encoding="utf-8"))),
        "held_out": len(
            json.loads((ROOT / "data/evals/held_out_claims.json").read_text(encoding="utf-8"))
        ),
        "floor_decision": round(floors["accuracy"] * 100),
        "floor_amount": round(floors["payout_accuracy"] * 100),
    }


def render(text: str, c: dict[str, int]) -> str:
    subs = [
        (r"tests-\d+%20python%2C%20\d+%20web", f"tests-{c['py']}%20python%2C%20{c['web']}%20web"),
        (r"red%20team-\d+%2F\d+%20held", f"red%20team-{c['held']}%2F{c['run']}%20held"),
        (
            r"\b\d+ Python tests and \d+ web tests",
            f"{c['py']} Python tests and {c['web']} web tests",
        ),
        (r"\b\d+ of \d+ attacks held", f"{c['held']} of {c['run']} attacks held"),
        (r"\b\d+ attacks in", f"{c['attacks']} attacks in"),
        (r"\bon \d+ labelled claims", f"on {c['exam']} labelled claims"),
        (r"\bAnother \d+, held out", f"Another {c['held_out']}, held out"),
        (r"\ba \d+-claim exam", f"a {c['exam']}-claim exam"),
        (
            r"Floors of \d+% right decisions and \d+% right amounts",
            f"Floors of {c['floor_decision']}% right decisions "
            f"and {c['floor_amount']}% right amounts",
        ),
    ]
    for pattern, repl in subs:
        text = re.sub(pattern, repl, text)
    return text


def main() -> None:
    c = counts()
    summary = (
        f"{c['py']} Python tests, {c['web']} web tests, {c['attacks']} attacks "
        f"({c['held']} of {c['run']} held), a {c['exam']}-claim exam"
    )
    old = README.read_text(encoding="utf-8")
    new = render(old, c)
    if "--write" in sys.argv:
        README.write_bytes(new.encode("utf-8"))
        print(f"README.md: {summary}")
        return
    if new != old:
        sys.exit(
            f"README.md counts are out of date ({summary}); "
            "run: uv run python scripts/readme-counts.py --write"
        )
    print(f"README.md counts match ({summary})")


if __name__ == "__main__":
    main()
