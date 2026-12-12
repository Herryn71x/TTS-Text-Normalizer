"""Banking and financial abbreviation expansion to Devanagari pronunciations."""

import re

# Exact-case acronyms (avoids colliding with English words like "pin", "pan", "id").
CASE_SENSITIVE_ABBREVIATIONS: dict[str, str] = {
    "PIN": "पिन",
    "PAN": "पैन",
    "ATM": "ए टी एम",
    "ID": "आई डी",
    "INR": "आई एन आर",
    "SMS": "एस एम एस",
    "GST": "जी एस टी",
    "TDS": "टी डी एस",
    "ECS": "ई सी एस",
    "NACH": "एन ए सी एच",
    "RBI": "आर बी आई",
    "SBI": "एस बी आई",
    "HDFC": "एच डी एफ सी",
    "ICICI": "आई सी आई सी आई",
}

# Unambiguous acronyms safe to match case-insensitively.
CASE_INSENSITIVE_ABBREVIATIONS: dict[str, str] = {
    "EMI": "ई एम आई",
    "KYC": "के वाई सी",
    "UPI": "यू पी आई",
    "OTP": "ओ टी पी",
    "IFSC": "आई एफ एस सी",
    "NEFT": "एन ई एफ टी",
    "RTGS": "आर टी जी एस",
    "IMPS": "आई एम पी एस",
    "UTR": "यू टी आर",
    "CVV": "सी वी वी",
    "MPIN": "एम पिन",
    "TPIN": "टी पिन",
}

_ALL_KEYS = tuple(
    sorted(
        set(CASE_SENSITIVE_ABBREVIATIONS) | set(CASE_INSENSITIVE_ABBREVIATIONS),
        key=len,
        reverse=True,
    )
)

ABBREVIATION_PATTERN = re.compile(
    r"\b(?:" + "|".join(re.escape(k) for k in _ALL_KEYS) + r")\b",
    re.IGNORECASE,
)


def replace_abbreviation_match(match: re.Match[str]) -> str | None:
    """Expand a matched banking abbreviation into Devanagari spoken form."""
    token = match.group(0)
    if token in CASE_SENSITIVE_ABBREVIATIONS:
        return CASE_SENSITIVE_ABBREVIATIONS[token]
    upper = token.upper()
    if upper in CASE_INSENSITIVE_ABBREVIATIONS:
        return CASE_INSENSITIVE_ABBREVIATIONS[upper]
    return None


def normalize_abbreviations(text: str) -> str:
    """Expand supported banking abbreviations in text to Devanagari."""
    return ABBREVIATION_PATTERN.sub(
        lambda m: replace_abbreviation_match(m) or m.group(0), text
    )
