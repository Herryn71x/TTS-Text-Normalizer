"""Detection and protection for phone numbers, OTPs, and account numbers."""

import re

# Indian mobile (+91 / 0 optional) and toll-free / landline numbers.
PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"(?:\+91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}"
    r"|1800[\s-]?\d{3}[\s-]?\d{4}"
    r"|0\d{2,4}[\s-]\d{6,8}"
    r")(?!\w)"
)

# OTPs, PINs, CVVs with cue word; captures prefix separately so abbreviations can still expand it.
OTP_PATTERN = re.compile(
    r"(?P<prefix>\b(?:OTP|M?PIN|TPIN|CVV|passcode|verification\s+code)\b"
    r"(?:\s*(?:is|:|-|#)\s*|\s+))"
    r"(?P<value>\d{4,8})\b",
    re.IGNORECASE,
)

# Cued account/card/reference numbers OR standalone X/*-masked numbers like XXXX1234.
ACCOUNT_PATTERN = re.compile(
    r"(?P<prefix>\b(?:account|acct|acc|a/c|card|utr|ref(?:erence)?|loan)"
    r"(?:\s+(?:no\.?|number|id|ending(?:\s+in)?))?"
    r"(?:\s*(?:is|:|-|#)\s*|\s+))"
    r"(?P<value>(?:[Xx*]{2,}[\s-]?)?\d{4,18}(?:[\s-]\d{4})*)\b"
    r"|(?<!\w)(?P<masked>[Xx*]{3,}[\s-]?\d{4})\b",
    re.IGNORECASE,
)


def preserve_phone_match(match: re.Match[str]) -> str:
    """Lock phone number digits unchanged so cardinal rules do not expand them."""
    return match.group(0)


def preserve_cued_entity_match(match: re.Match[str]) -> tuple[str, str] | str:
    """Lock OTP/account digits unchanged while leaving cue words unlocked."""
    prefix = match.groupdict().get("prefix")
    value = match.groupdict().get("value")
    if prefix is not None and value is not None:
        return (prefix, value)
    return match.group(0)


def normalize_entities(text: str) -> str:
    """Standalone pass (digits remain unchanged per project preference)."""
    return text
