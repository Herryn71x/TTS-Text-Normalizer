"""Indian rupee currency normalization (₹, Rs., INR, paise, lakh/crore forms)."""

import re

from vaani_tn.numbers import MAX_SUPPORTED_NUMBER, int_to_hindi

_SCALE_WORDS: dict[str, str] = {
    "lakh": "लाख",
    "lakhs": "लाख",
    "lac": "लाख",
    "lacs": "लाख",
    "crore": "करोड़",
    "crores": "करोड़",
    "cr": "करोड़",
}

CURRENCY_PATTERN = re.compile(
    r"(?<![A-Za-z])(?:₹|Rs\.?|INR)\s*"
    r"(?P<amount>\d{1,2}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+|\d+)"
    r"(?:\.(?P<fraction>\d+))?"
    r"(?:\s+(?P<scale>lakhs?|lacs?|crores?|cr)\.?\b)?"
    r"(?!\.\d)",
    re.IGNORECASE,
)


def _format_scaled_currency(
    raw_amount: str, fraction: str | None, scale_key: str
) -> str | None:
    scale_hindi = _SCALE_WORDS[scale_key.lower()]
    if fraction is not None:
        # Per project spec: keep decimal digits like "1.5" unchanged with Hindi scale word.
        return f"{raw_amount}.{fraction} {scale_hindi} रुपये"

    value = int(raw_amount.replace(",", ""))
    if value > MAX_SUPPORTED_NUMBER:
        return None
    return f"{int_to_hindi(value)} {scale_hindi} रुपये"


def _format_rupees_paise(raw_amount: str, fraction: str | None) -> str | None:
    rupees = int(raw_amount.replace(",", ""))
    if rupees > MAX_SUPPORTED_NUMBER:
        return None

    paise = 0
    if fraction is not None:
        if len(fraction) > 2:
            return None
        paise = int(fraction.ljust(2, "0"))

    parts: list[str] = []
    if rupees > 0 or paise == 0:
        rupee_unit = "रुपया" if rupees == 1 else "रुपये"
        parts.append(f"{int_to_hindi(rupees)} {rupee_unit}")

    if paise > 0:
        paise_unit = "पैसा" if paise == 1 else "पैसे"
        parts.append(f"{int_to_hindi(paise)} {paise_unit}")

    return " ".join(parts)


def replace_currency_match(match: re.Match[str]) -> str | None:
    """Convert a matched rupee expression to spoken Devanagari words."""
    raw_amount = match.group("amount")
    fraction = match.group("fraction")
    scale = match.group("scale")

    if scale:
        return _format_scaled_currency(raw_amount, fraction, scale)
    return _format_rupees_paise(raw_amount, fraction)


def normalize_currency(text: str) -> str:
    """Normalize Indian rupee expressions in text."""
    return CURRENCY_PATTERN.sub(
        lambda m: replace_currency_match(m) or m.group(0), text
    )
