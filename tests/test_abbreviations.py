"""Tests for banking abbreviations expansion and toggle."""

import pytest

from vaani_tn.abbreviations import normalize_abbreviations
from vaani_tn.pipeline import normalize

ABBREVIATION_CASES = [
    ("Pay EMI on time", "Pay ई एम आई on time"),
    ("Complete KYC via UPI", "Complete के वाई सी via यू पी आई"),
    ("Check IFSC and UTR", "Check आई एफ एस सी and यू टी आर"),
    ("Enter PIN and PAN", "Enter पिन and पैन"),
    ("NEFT, RTGS, IMPS", "एन ई एफ टी, आर टी जी एस, आई एम पी एस"),
    ("ATM SMS GST TDS", "ए टी एम एस एम एस जी एस टी टी डी एस"),
    ("RBI SBI HDFC ICICI", "आर बी आई एस बी आई एच डी एफ सी आई सी आई सी आई"),
    ("lower emi and kyc", "lower ई एम आई and के वाई सी"),
]


@pytest.mark.parametrize("text, expected", ABBREVIATION_CASES)
def test_normalize_abbreviations(text: str, expected: str) -> None:
    assert normalize_abbreviations(text) == expected


def test_lowercase_english_words_not_confused_with_abbreviations() -> None:
    assert normalize_abbreviations("Use a safety pin and frying pan") == (
        "Use a safety pin and frying pan"
    )
    assert normalize_abbreviations("My student id") == "My student id"


def test_pipeline_abbreviation_toggle() -> None:
    text = "EMI ₹2,500 due on 5/1"
    assert normalize(text, expand_abbreviations=True) == (
        "ई एम आई दो हज़ार पाँच सौ रुपये due on पाँच जनवरी"
    )
    assert normalize(text, expand_abbreviations=False) == (
        "EMI दो हज़ार पाँच सौ रुपये due on पाँच जनवरी"
    )
