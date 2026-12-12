"""Decimal and percentage normalization in Devanagari Hindi."""

import re

from vaani_tn.numbers import HINDI_0_TO_99, MAX_SUPPORTED_NUMBER, int_to_hindi

_NUM_CORE = r"(?P<int>\d{1,2}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+|\d+)"

PERCENTAGE_PATTERN = re.compile(
    rf"(?<![\w./-]){_NUM_CORE}(?:\.(?P<frac>\d+))?\s*(?:%|percent\b|pct\b)",
    re.IGNORECASE,
)

DECIMAL_PATTERN = re.compile(
    rf"(?<![\w./-]){_NUM_CORE}\.(?P<frac>\d+)(?![\w./-])"
)


def _format_decimal_parts(raw_int: str, frac: str | None) -> str | None:
    int_val = int(raw_int.replace(",", ""))
    if int_val > MAX_SUPPORTED_NUMBER:
        return None
    int_words = int_to_hindi(int_val)
    if frac is None:
        return int_words
    frac_words = " ".join(HINDI_0_TO_99[int(digit)] for digit in frac)
    return f"{int_words} दशमलव {frac_words}"


def replace_percentage_match(match: re.Match[str]) -> str | None:
    """Convert percentage (e.g. '12.5%') to Hindi ('बारह दशमलव पाँच प्रतिशत')."""
    spoken = _format_decimal_parts(match.group("int"), match.group("frac"))
    if spoken is None:
        return None
    return f"{spoken} प्रतिशत"


def replace_decimal_match(match: re.Match[str]) -> str | None:
    """Convert decimal (e.g. '3.14') to Hindi ('तीन दशमलव एक चार')."""
    return _format_decimal_parts(match.group("int"), match.group("frac"))


def normalize_decimals_pct(text: str) -> str:
    """Standalone normalizer for percentages and decimals."""
    result = PERCENTAGE_PATTERN.sub(
        lambda m: replace_percentage_match(m) or m.group(0), text
    )
    result = DECIMAL_PATTERN.sub(
        lambda m: replace_decimal_match(m) or m.group(0), result
    )
    return result
