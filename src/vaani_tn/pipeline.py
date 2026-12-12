"""Ordered text-normalization pipeline with span protection."""

from vaani_tn.abbreviations import ABBREVIATION_PATTERN, replace_abbreviation_match
from vaani_tn.currency import CURRENCY_PATTERN, replace_currency_match
from vaani_tn.dates_times import (
    CUED_DATE_PATTERN,
    FRACTION_PATTERN,
    FULL_DATE_PATTERN,
    TIME_PATTERN,
    replace_cued_date_match,
    replace_fraction_match,
    replace_full_date_match,
    replace_time_match,
)
from vaani_tn.decimals_pct import (
    DECIMAL_PATTERN,
    PERCENTAGE_PATTERN,
    replace_decimal_match,
    replace_percentage_match,
)
from vaani_tn.engine import Rule, TraceEvent, run_rules
from vaani_tn.entities import (
    ACCOUNT_PATTERN,
    OTP_PATTERN,
    PHONE_PATTERN,
    preserve_cued_entity_match,
    preserve_phone_match,
)
from vaani_tn.numbers import CARDINAL_PATTERN, replace_cardinal_match

# Precedence order: higher-priority patterns run first and lock their matched spans
# so lower-priority rules (e.g. plain numbers) cannot re-process them.
CORE_RULES: tuple[Rule, ...] = (
    Rule("currency", CURRENCY_PATTERN, replace_currency_match),
    Rule("dates_full", FULL_DATE_PATTERN, replace_full_date_match),
    Rule("dates_cued", CUED_DATE_PATTERN, replace_cued_date_match),
    Rule("times", TIME_PATTERN, replace_time_match),
    Rule("percentages", PERCENTAGE_PATTERN, replace_percentage_match),
    Rule("decimals", DECIMAL_PATTERN, replace_decimal_match),
    Rule("fractions", FRACTION_PATTERN, replace_fraction_match),
    Rule("phone", PHONE_PATTERN, preserve_phone_match),
    Rule("otp", OTP_PATTERN, preserve_cued_entity_match),
    Rule("account", ACCOUNT_PATTERN, preserve_cued_entity_match),
    Rule("numbers", CARDINAL_PATTERN, replace_cardinal_match),
)

ABBREVIATION_RULE = Rule("abbreviations", ABBREVIATION_PATTERN, replace_abbreviation_match)

DEFAULT_RULES: tuple[Rule, ...] = CORE_RULES + (ABBREVIATION_RULE,)


def normalize_with_trace(
    text: str,
    rules: tuple[Rule, ...] | None = None,
    expand_abbreviations: bool = True,
) -> tuple[str, list[TraceEvent]]:
    """Normalize text in rule order and return (normalized_text, trace_events)."""
    active_rules = (
        rules
        if rules is not None
        else (DEFAULT_RULES if expand_abbreviations else CORE_RULES)
    )
    return run_rules(text, active_rules)


def normalize(
    text: str,
    rules: tuple[Rule, ...] | None = None,
    expand_abbreviations: bool = True,
) -> str:
    """Normalize Hindi/Hinglish text into speakable Devanagari + preserved English."""
    normalized_text, _ = normalize_with_trace(
        text, rules=rules, expand_abbreviations=expand_abbreviations
    )
    return normalized_text


__all__ = [
    "ABBREVIATION_RULE",
    "CORE_RULES",
    "DEFAULT_RULES",
    "Rule",
    "TraceEvent",
    "normalize",
    "normalize_with_trace",
]
