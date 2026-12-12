"""Indian cardinal number conversion (0 to 99,99,99,999) in Devanagari."""

import re

MAX_SUPPORTED_NUMBER = 999_999_999  # 99 crore 99 lakh 99 thousand 999

# Hindi numbers 0-99 are non-compositional and must be looked up directly.
HINDI_0_TO_99: tuple[str, ...] = (
    "शून्य",      # 0
    "एक",        # 1
    "दो",        # 2
    "तीन",       # 3
    "चार",       # 4
    "पाँच",      # 5
    "छह",        # 6
    "सात",       # 7
    "आठ",        # 8
    "नौ",        # 9
    "दस",        # 10
    "ग्यारह",    # 11
    "बारह",      # 12
    "तेरह",      # 13
    "चौदह",      # 14
    "पंद्रह",     # 15
    "सोलह",      # 16
    "सत्रह",      # 17
    "अठारह",     # 18
    "उन्नीस",    # 19
    "बीस",       # 20
    "इक्कीस",    # 21
    "बाईस",      # 22
    "तेईस",      # 23
    "चौबीस",     # 24
    "पच्चीस",    # 25
    "छब्बीस",    # 26
    "सत्ताईस",   # 27
    "अट्ठाईस",   # 28
    "उनतीस",     # 29
    "तीस",       # 30
    "इकतीस",     # 31
    "बत्तीस",    # 32
    "तैंतीस",    # 33
    "चौंतीस",    # 34
    "पैंतीस",    # 35
    "छत्तीस",    # 36
    "सैंतीस",    # 37
    "अड़तीस",    # 38
    "उनतालीस",   # 39
    "चालीस",     # 40
    "इकतालीस",   # 41
    "बयालीस",    # 42
    "तैंतालीस",  # 43
    "चवालीस",    # 44
    "पैंतालीस",  # 45
    "छियालीस",   # 46
    "सैंतालीस",  # 47
    "अड़तालीस",  # 48
    "उनचास",     # 49
    "पचास",      # 50
    "इक्यावन",   # 51
    "बावन",      # 52
    "तिरेपन",    # 53
    "चौवन",      # 54
    "पचपन",      # 55
    "छप्पन",     # 56
    "सत्तावन",   # 57
    "अट्ठावन",   # 58
    "उनसठ",      # 59
    "साठ",       # 60
    "इकसठ",      # 61
    "बासठ",      # 62
    "तिरसठ",     # 63
    "चौंसठ",     # 64
    "पैंसठ",     # 65
    "छियासठ",    # 66
    "सड़सठ",     # 67
    "अड़सठ",     # 68
    "उनहत्तर",   # 69
    "सत्तर",     # 70
    "इकहत्तर",   # 71
    "बहत्तर",    # 72
    "तिहत्तर",   # 73
    "चौहत्तर",   # 74
    "पचहत्तर",   # 75
    "छिहत्तर",   # 76
    "सतहत्तर",   # 77
    "अठहत्तर",   # 78
    "उनासी",     # 79
    "अस्सी",     # 80
    "इक्यासी",   # 81
    "बयासी",     # 82
    "तिरासी",    # 83
    "चौरासी",    # 84
    "पचासी",     # 85
    "छियासी",    # 86
    "सतासी",     # 87
    "अठासी",     # 88
    "नवासी",     # 89
    "नब्बे",     # 90
    "इक्यानवे",  # 91
    "बानवे",     # 92
    "तिरानवे",   # 93
    "चौरानवे",   # 94
    "पचानवे",    # 95
    "छियानवे",   # 96
    "सत्तानवे",  # 97
    "अट्ठानवे",  # 98
    "निन्यानवे", # 99
)

_INDIAN_UNITS: tuple[tuple[int, str], ...] = (
    (10_000_000, "करोड़"),
    (100_000, "लाख"),
    (1_000, "हज़ार"),
    (100, "सौ"),
)

# Matches standalone integers with Indian commas (2,50,000), international commas
# (1,000,000), or plain digits, avoiding decimals, dates, times, and alphanumeric IDs.
CARDINAL_PATTERN = re.compile(
    r"(?<![\w./:-])"
    r"(?:\d{1,2}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+|\d+)"
    r"(?![\w./:-]|,\d)"
)


def int_to_hindi(number: int) -> str:
    """Convert an integer in [0, 999_999_999] into Hindi Devanagari words."""
    if not isinstance(number, int) or isinstance(number, bool):
        raise TypeError(f"Expected int, got {type(number).__name__}")
    if number < 0 or number > MAX_SUPPORTED_NUMBER:
        raise ValueError(
            f"Number {number} out of supported range [0, {MAX_SUPPORTED_NUMBER}]"
        )
    if number < 100:
        return HINDI_0_TO_99[number]

    parts: list[str] = []
    remainder = number
    for divisor, unit_word in _INDIAN_UNITS:
        quotient, remainder = divmod(remainder, divisor)
        if quotient:
            parts.append(f"{HINDI_0_TO_99[quotient]} {unit_word}")

    if remainder:
        parts.append(HINDI_0_TO_99[remainder])

    return " ".join(parts)


def replace_cardinal_match(match: re.Match[str]) -> str | None:
    """Convert a regex match to Hindi words, or None if outside [0, 99 crore]."""
    value = int(match.group(0).replace(",", ""))
    if value > MAX_SUPPORTED_NUMBER:
        return None
    return int_to_hindi(value)


def normalize_numbers(text: str) -> str:
    """Replace standalone cardinal numbers (0 to 99 crore) in text with Hindi words."""
    return CARDINAL_PATTERN.sub(
        lambda m: replace_cardinal_match(m) or m.group(0), text
    )
