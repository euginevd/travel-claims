"""The docs hold together: each decision record has its headings and is in the index, each
runbook follows the template, the spec has its pages, and every relative link resolves."""

import re
from pathlib import Path

from undercover_api.threats import FRAMEWORKS

ROOT = Path(__file__).resolve().parents[2]
DECISIONS = ROOT / "docs/decisions"
RUNBOOKS = ROOT / "docs/runbooks"
RECORD = [
    "## Context",
    "## Risks",
    "## Decision",
    "## Rationale",
    "## Alternatives",
    "## Implications",
    "## Review",
]
LAST_OLD = 104  # these leave out a heading they never had an answer for
RUNBOOK = [
    "## When to use",
    "## Who runs it",
    "## Steps",
    "## How to confirm it worked",
    "## How to undo it",
    "## Who to tell",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def headings_of(path: Path, wanted: list[str]) -> list[str]:
    return [line for line in read(path).splitlines() if line in wanted]


def decision_records() -> list[Path]:
    """Every record, with the replaced ones in archive/."""
    return sorted(DECISIONS.rglob("[0-9]*.md"), key=lambda path: path.name)


def test_decision_records_are_numbered_complete_and_in_the_index() -> None:
    records = decision_records()
    assert [int(p.name[:4]) for p in records] == list(range(1, len(records) + 1))
    index = read(DECISIONS / "README.md")
    for path in records:
        found = [line for line in read(path).splitlines() if line.startswith("## ")]
        assert found == [heading for heading in RECORD if heading in found], path.name
        must = ["## Decision"] if int(path.name[:4]) <= LAST_OLD else RECORD
        assert all(heading in found for heading in must if heading != "## Alternatives"), path.name
        status = r"\*\*Status:\*\* (Proposed|Accepted|Superseded|Withdrawn|Draft)\b"
        assert re.search(status, read(path)), path.name
        assert read(path).startswith(f"# {path.name[:4]}. "), path.name
        assert f"]({path.relative_to(DECISIONS).as_posix()})" in index, path.name


def test_a_superseded_decision_says_so_where_its_successor_does() -> None:
    for path in decision_records():
        for old in re.findall(r"It supersedes decisions? ([\d, and]+)\.", read(path)):
            for number in re.findall(r"\d+", old):
                earlier = next(DECISIONS.rglob(f"{int(number):04d}-*.md"))
                assert f"Superseded by [{path.name[:4]}]" in read(earlier), earlier.name


def test_cited_decisions_exist() -> None:
    newest = len(decision_records())
    suffixes = {".md", ".py", ".ts", ".tsx", ".tf", ".yaml", ".yml", ".sh"}
    skipped = {"node_modules", ".venv", "dist", ".terraform", ".git"}
    for folder, inside, files in ROOT.walk():
        inside[:] = [name for name in inside if name not in skipped]
        for path in (folder / name for name in files if Path(name).suffix in suffixes):
            for number in re.findall(r"\b[Dd]ecision (\d+)\b", read(path)):
                assert 1 <= int(number) <= newest, f"{path}: decision {number}"


def test_runbooks_follow_the_template_and_are_in_the_index() -> None:
    books = [p for p in RUNBOOKS.glob("*.md") if p.name != "README.md"]
    index = read(RUNBOOKS / "README.md")
    for path in books:
        assert headings_of(path, RUNBOOK) == RUNBOOK, path.name
        assert f"]({path.name})" in index, path.name
    for needed in ("switch-the-agent-off", "pause-payouts", "roll-back", "replay-claims"):
        assert (RUNBOOKS / f"{needed}.md").exists()


def test_the_spec_has_its_pages_and_its_profile() -> None:
    pages = {p.stem for p in (ROOT / "docs/spec").glob("*.md")}
    assert pages == {"README", "agents", "data", "platform", "security", "assurance"}
    assert re.search(
        r"^Profile: `(prototype|production)`", read(ROOT / "docs/spec/README.md"), re.M
    )


def test_the_security_mappings_match_the_code() -> None:
    page = read(ROOT / "docs/spec/security.md")
    for _, _, _, risks in FRAMEWORKS:
        for risk in risks:
            row = f"| {risk.id} | {risk.risk} | "
            line = next((li for li in page.splitlines() if li.startswith(row)), "")
            assert line.endswith(f"| {risk.control} |"), risk.id


def test_relative_links_resolve() -> None:
    broken: list[str] = []
    pages = [*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"), ROOT / "data/README.md"]
    for page in pages:
        for link in re.findall(r"\]\(([^)\s]+)\)", read(page)):
            if re.match(r"[a-z]+:", link):
                continue
            target, _, anchor = link.partition("#")
            path = (page.parent / target).resolve() if target else page
            lost = bool(anchor) and path.suffix == ".md" and path.exists()
            if not path.exists() or (lost and anchor not in anchors(path)):
                broken.append(f"{page.relative_to(ROOT)}: {link}")
    assert broken == []


def anchors(page: Path) -> set[str]:
    """The anchors GitHub gives a page's headings."""
    heads = re.findall(r"^#+ (.+)$", read(page), re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}
