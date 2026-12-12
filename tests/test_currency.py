"""Tests for Indian rupee currency normalization.

Please verify each expected string and add any extra edge cases you want.
"""

import pytest

from vaani_tn.currency import normalize_currency

CURRENCY_CASES = [
    ("EMI ₹2,500 due", "EMI दो हज़ार पाँच सौ रुपये due"),
    ("Pay Rs. 2,50,000 today", "Pay दो लाख पचास हज़ार रुपये today"),
    ("Pay Rs 500", "Pay पाँच सौ रुपये"),
    ("Amount INR 12,34,567", "Amount बारह लाख चौंतीस हज़ार पाँच सौ सड़सठ रुपये"),
    ("Balance INR 1", "Balance एक रुपया"),
    ("Balance ₹0", "Balance शून्य रुपये"),
    ("Amount ₹2,500.50", "Amount दो हज़ार पाँच सौ रुपये पचास पैसे"),
    ("Exact ₹1.01", "Exact एक रुपया एक पैसा"),
    ("Coin ₹0.01", "Coin एक पैसा"),
    ("Fee ₹0.75", "Fee पचहत्तर पैसे"),
    ("Fine ₹10.05", "Fine दस रुपये पाँच पैसे"),
    ("Half ₹10.5", "Half दस रुपये पचास पैसे"),
    ("Total ₹100.00", "Total एक सौ रुपये"),
    ("Zero ₹0.00", "Zero शून्य रुपये"),
    ("Loan ₹1.5 lakh", "Loan 1.5 लाख रुपये"),
    ("Grant ₹ 2.75 crore", "Grant 2.75 करोड़ रुपये"),
    ("Corpus INR 50 lakhs", "Corpus पचास लाख रुपये"),
    ("Fund Rs. 25 crore", "Fund पच्चीस करोड़ रुपये"),
]


@pytest.mark.parametrize("text, expected", CURRENCY_CASES)
def test_normalize_currency(text: str, expected: str) -> None:
    assert normalize_currency(text) == expected


def test_currency_ignores_invalid_words_and_huge_amounts() -> None:
    assert normalize_currency("cars 500") == "cars 500"
    assert normalize_currency("₹1000000000") == "₹1000000000"
    assert normalize_currency("₹10.125") == "₹10.125"
