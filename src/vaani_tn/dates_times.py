"""Date, time, and fraction normalization in Devanagari Hindi."""

from datetime import date
import re

from vaani_tn.engine import Rule, run_rules
from vaani_tn.numbers import MAX_SUPPORTED_NUMBER, int_to_hindi

MONTH_NAMES_HINDI: tuple[str, ...] = (
    "",
    "जनवरी",    # 1
    "फ़रवरी",    # 2
    "मार्च",     # 3
    "अप्रैल",    # 4
    "मई",       # 5
    "जून",      # 6
    "जुलाई",    # 7
    "अगस्त",    # 8
    "सितंबर",    # 9
    "अक्टूबर",   # 10
    "नवंबर",     # 11
    "दिसंबर",    # 12
)

_MAX_DAYS_IN_MONTH: tuple[int, ...] = (0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

# Matches DD/MM/YYYY or DD-MM-YYYY anywhere (unambiguous due to 4-digit year).
FULL_DATE_PATTERN = re.compile(
    r"(?<![\w./-])(?P<day>\d{1,2})([/-])(?P<month>\d{1,2})\2(?P<year>\d{4})(?![\w./-])"
)

# Matches D/M or D-M only when preceded by a date cue word (disambiguates 5/1 vs 1/2).
CUED_DATE_PATTERN = re.compile(
    r"\b(?P<cue>on|due(?:\s+on)?|date|dated|till|until|by|from|before|after|since)"
    r"\s+(?P<day>\d{1,2})[/-](?P<month>\d{1,2})(?![\w./-])",
    re.IGNORECASE,
)

# Matches fractions like 1/2 or 3/4 (runs after date rules).
FRACTION_PATTERN = re.compile(
    r"(?<![\w./-])(?P<num>\d+)/(?P<den>\d+)(?![\w./-])"
)

# Matches HH:MM[:SS] with optional AM/PM or A.M./P.M. (without eating sentence-ending "." after AM/PM).
TIME_PATTERN = re.compile(
    r"(?<![\w:])(?P<hour>\d{1,2}):(?P<minute>\d{2})(?::(?P<second>\d{2}))?"
    r"(?:\s*(?P<period>[ap]\.m\.|[ap]m))?(?![\w:])",
    re.IGNORECASE,
)


def replace_full_date_match(match: re.Match[str]) -> str:
    """Convert DD/MM/YYYY or DD-MM-YYYY to Hindi spoken date, or lock if invalid."""
    day = int(match.group("day"))
    month = int(match.group("month"))
    year = int(match.group("year"))
    try:
        date(year, month, day)
    except ValueError:
        return match.group(0)
    return f"{int_to_hindi(day)} {MONTH_NAMES_HINDI[month]} {int_to_hindi(year)}"


def replace_cued_date_match(match: re.Match[str]) -> str:
    """Convert context-cued D/M (e.g. 'due on 5/1') to Hindi date, or lock if invalid."""
    cue = match.group("cue")
    day = int(match.group("day"))
    month = int(match.group("month"))
    if not (1 <= month <= 12 and 1 <= day <= _MAX_DAYS_IN_MONTH[month]):
        # Return unchanged so fractions/numbers rules do not misread an invalid date like 31/02.
        return match.group(0)
    return f"{cue} {int_to_hindi(day)} {MONTH_NAMES_HINDI[month]}"


def replace_fraction_match(match: re.Match[str]) -> str | None:
    """Convert a numeric fraction (e.g. '1/2') to Hindi ('एक बटा दो')."""
    num = int(match.group("num"))
    den = int(match.group("den"))
    if den == 0 or num > MAX_SUPPORTED_NUMBER or den > MAX_SUPPORTED_NUMBER:
        return None
    return f"{int_to_hindi(num)} बटा {int_to_hindi(den)}"


def _hindi_period(hour: int, period_raw: str) -> str:
    period = period_raw.replace(".", "").lower()
    if period == "am":
        if hour == 12 or 1 <= hour <= 3:
            return "रात"
        return "सुबह"
    if hour == 12 or 1 <= hour <= 3:
        return "दोपहर"
    if 4 <= hour <= 7:
        return "शाम"
    return "रात"


def replace_time_match(match: re.Match[str]) -> str | None:
    """Convert time (e.g. '10:30 AM', '14:00') to Hindi spoken words."""
    hour = int(match.group("hour"))
    minute = int(match.group("minute"))
    second_raw = match.group("second")
    second = int(second_raw) if second_raw is not None else 0
    period_raw = match.group("period")

    if not (0 <= minute <= 59 and 0 <= second <= 59):
        return None

    if period_raw:
        if not (1 <= hour <= 12):
            return None
        prefix = f"{_hindi_period(hour, period_raw)} "
    else:
        if not (0 <= hour <= 23):
            return None
        prefix = ""

    hour_word = int_to_hindi(hour)
    if minute == 0 and second == 0:
        return f"{prefix}{hour_word} बजे"

    parts = [f"{prefix}{hour_word} बजकर {int_to_hindi(minute)} मिनट"]
    if second > 0:
        parts.append(f"{int_to_hindi(second)} सेकंड")
    return " ".join(parts)


_DATE_TIME_RULES: tuple[Rule, ...] = (
    Rule("dates_full", FULL_DATE_PATTERN, replace_full_date_match),
    Rule("dates_cued", CUED_DATE_PATTERN, replace_cued_date_match),
    Rule("times", TIME_PATTERN, replace_time_match),
    Rule("fractions", FRACTION_PATTERN, replace_fraction_match),
)


def normalize_dates_times(text: str) -> str:
    """Standalone normalizer for dates, times, and fractions."""
    normalized, _ = run_rules(text, _DATE_TIME_RULES)
    return normalized
