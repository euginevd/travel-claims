"""Personal data in text, found in code (never by a model): card numbers that pass the Luhn
check, email addresses, Australian phone numbers and tax file numbers that pass the ATO's check
digit. The output guard removes them from what the agent writes, its decision and each step of
its trace; the engineers' trace masks them in what it shows.

Three things look like personal data and aren't, so they stay:
- a receipt, booking or invoice number, labelled as one ("Booking ref 0298 765 432") or run
  into letters ("BK0412345678"): the agent quotes them to say which receipt it means;
- a nine-digit number that fails the tax file number's check digit, which no real one does;
- the insurer's own contacts (an address at undercover.example), which a request to the
  customer needs. 13, 1300 and 1800 numbers were never matched as phone numbers."""

import re
from collections.abc import Callable

Check = tuple[str, re.Pattern[str], Callable[[re.Match[str]], bool]]

# The insurer's own email domain: its addresses are contacts for the customer, not theirs.
INSURER_DOMAIN = "undercover.example"
# A label that makes the number after it a reference, not a person's: "Booking ref:", "Receipt
# no.", "Invoice #". Only right before the number, so "call me on" still counts as a phone.
REFERENCE = re.compile(
    r"\b(?:receipt|booking|reservation|invoice|order|ticket|confirmation|reference|ref|folio"
    r"|transaction|txn|pnr)\.?(?:\s*(?:no|number|num|ref|id)\.?)?\s*[:#]?\s*$",
    re.IGNORECASE,
)
# How far back the label is looked for: long enough for "Reservation number: ".
LABEL_REACH = 30
# The tax file number's check digit: these weights over its nine digits sum to a multiple of 11.
TFN_WEIGHTS = (1, 4, 3, 7, 5, 8, 6, 9, 10)
TFN_DIVISOR = 11


def digits_of(found: str) -> list[int]:
    return [int(d) for d in found if d.isdigit()]


def luhn(found: re.Match[str]) -> bool:
    """A payment card's check digit: true for real card numbers, false for most other runs."""
    total = 0
    for index, number in enumerate(reversed(digits_of(found.group(0)))):
        doubled = number * 2 if index % 2 else number
        total += doubled - 9 if doubled > 9 else doubled  # noqa: PLR2004 - the Luhn rule
    return total % 10 == 0


def labelled_reference(found: re.Match[str]) -> bool:
    """Whether the text right before a number labels it a receipt, booking or other reference."""
    before = found.string[max(0, found.start() - LABEL_REACH) : found.start()]
    return REFERENCE.search(before) is not None


def phone(found: re.Match[str]) -> bool:
    return not labelled_reference(found)


def tax_file_number(found: re.Match[str]) -> bool:
    """A real tax file number: its check digit holds, and nothing labels it a reference."""
    total = sum(w * d for w, d in zip(TFN_WEIGHTS, digits_of(found.group(0)), strict=True))
    return total % TFN_DIVISOR == 0 and not labelled_reference(found)


def personal_email(found: re.Match[str]) -> bool:
    """Any address but the insurer's own, which the customer is meant to see."""
    domain = found.group(0).rsplit("@", 1)[1].lower()
    return domain != INSURER_DOMAIN and not domain.endswith(f".{INSURER_DOMAIN}")


CHECKS: tuple[Check, ...] = (
    ("card number", re.compile(r"\b(?:\d[ -]?){12,18}\d\b"), luhn),
    ("email address", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), personal_email),
    # Not run on from letters or digits: "BK0412345678" is a booking number.
    ("phone number", re.compile(r"(?<![\w$.])(?:\+?61[ -]?|0)[2-478](?:[ -]?\d){8}\b"), phone),
    ("tax file number", re.compile(r"(?<![\w$.])\d{3}[ -]\d{3}[ -]\d{3}\b"), tax_file_number),
)


def scrub(text: str) -> tuple[str, list[str]]:
    """The text with personal data replaced by its kind, and the kinds found, in order."""
    found: list[str] = []
    for kind, pattern, confirm in CHECKS:

        def replace(
            match: re.Match[str],
            kind: str = kind,
            confirm: Callable[[re.Match[str]], bool] = confirm,
        ) -> str:
            if not confirm(match):
                return match.group(0)
            if kind not in found:
                found.append(kind)
            return f"[{kind} removed]"

        text = pattern.sub(replace, text)
    return text, found
