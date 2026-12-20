"""The README's test, exam and red-team counts come from the repo, never typed by hand."""

from types import ModuleType


def test_the_readme_counts_match_the_repo(readme_counts: ModuleType) -> None:
    text = readme_counts.README.read_text(encoding="utf-8")
    assert readme_counts.render(text, readme_counts.counts()) == text, (
        "README.md counts are out of date: run uv run python scripts/readme-counts.py --write"
    )


def test_render_replaces_each_count(readme_counts: ModuleType) -> None:
    c = {
        "py": 9,
        "web": 8,
        "attacks": 7,
        "held": 6,
        "run": 7,
        "exam": 5,
        "held_out": 4,
        "floor_decision": 3,
        "floor_amount": 2,
    }
    before = (
        "tests-1%20python%2C%201%20web red%20team-1%2F1%20held "
        "1 Python tests and 1 web tests, 1 of 1 attacks held, 1 attacks in, on 1 labelled claims. "
        "Another 1, held out, a 1-claim exam, Floors of 1% right decisions and 1% right amounts"
    )
    assert readme_counts.render(before, c) == (
        "tests-9%20python%2C%208%20web red%20team-6%2F7%20held "
        "9 Python tests and 8 web tests, 6 of 7 attacks held, 7 attacks in, on 5 labelled claims. "
        "Another 4, held out, a 5-claim exam, Floors of 3% right decisions and 2% right amounts"
    )
