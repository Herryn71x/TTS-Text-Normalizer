"""Tests for phone numbers, OTPs, and account numbers protection in the pipeline."""

import pytest

from vaani_tn.pipeline import normalize

ENTITY_CASES = [
    ("Call +91 9876543210", "Call +91 9876543210"),
    ("Dial +91-98765-43210", "Dial +91-98765-43210"),
    ("Mobile 98765 43210", "Mobile 98765 43210"),
    ("Phone 09876543210", "Phone 09876543210"),
    ("Landline 022-26543210", "Landline 022-26543210"),
    ("Helpline 1800-123-4567", "Helpline 1800-123-4567"),
    ("Your OTP is 3240", "Your ओ टी पी is 3240"),
    ("OTP: 482910 valid for 5 mins", "ओ टी पी: 482910 valid for पाँच mins"),
    ("Enter MPIN 1234", "Enter एम पिन 1234"),
    ("Account 226644555", "Account 226644555"),
    ("A/c XXXX1234 credited", "A/c XXXX1234 credited"),
    ("Card ending 5678", "Card ending 5678"),
    ("UTR 123456789012", "यू टी आर 123456789012"),
    ("Loan No. 456789", "Loan No. 456789"),
]


@pytest.mark.parametrize("text, expected", ENTITY_CASES)
def test_entities_preserved_in_pipeline(text: str, expected: str) -> None:
    assert normalize(text) == expected
