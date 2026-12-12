"""Tests for decimals and percentages normalization.

Please verify each expected string.
"""

import pytest

from vaani_tn.decimals_pct import normalize_decimals_pct

DECIMALS_PCT_CASES = [
    ("Zero 0%", "Zero शून्य प्रतिशत"),
    ("Full 100%", "Full एक सौ प्रतिशत"),
    ("Interest 12%", "Interest बारह प्रतिशत"),
    ("Rate 12.5%", "Rate बारह दशमलव पाँच प्रतिशत"),
    ("Space 12.5 %", "Space बारह दशमलव पाँच प्रतिशत"),
    ("Tiny 0.5%", "Tiny शून्य दशमलव पाँच प्रतिशत"),
    ("Share 8.25 percent", "Share आठ दशमलव दो पाँच प्रतिशत"),
    ("Tax 18.75 pct", "Tax अठारह दशमलव सात पाँच प्रतिशत"),
    ("Pi is 3.14", "Pi is तीन दशमलव एक चार"),
    ("Value 0.05", "Value शून्य दशमलव शून्य पाँच"),
    ("Score 99.90", "Score निन्यानवे दशमलव नौ शून्य"),
    ("Small 10.001", "Small दस दशमलव शून्य शून्य एक"),
    ("Grouped 1,250.75", "Grouped एक हज़ार दो सौ पचास दशमलव सात पाँच"),
]


@pytest.mark.parametrize("text, expected", DECIMALS_PCT_CASES)
def test_normalize_decimals_pct(text: str, expected: str) -> None:
    assert normalize_decimals_pct(text) == expected


def test_version_and_ip_not_corrupted() -> None:
    assert normalize_decimals_pct("Version v2.5") == "Version v2.5"
    assert normalize_decimals_pct("IP 1.2.3.4") == "IP 1.2.3.4"
