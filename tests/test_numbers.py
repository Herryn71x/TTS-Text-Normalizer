"""Tests for Indian cardinal numbers (0 to 99 crore).

Please review and verify each expected Devanagari string below.
"""

import pytest

from vaani_tn.numbers import int_to_hindi, normalize_numbers

INT_CASES = [
    (0, "शून्य"),
    (5, "पाँच"),
    (19, "उन्नीस"),
    (29, "उनतीस"),
    (39, "उनतालीस"),
    (49, "उनचास"),
    (53, "तिरेपन"),
    (59, "उनसठ"),
    (69, "उनहत्तर"),
    (79, "उनासी"),
    (89, "नवासी"),
    (99, "निन्यानवे"),
    (100, "एक सौ"),
    (101, "एक सौ एक"),
    (1005, "एक हज़ार पाँच"),
    (2500, "दो हज़ार पाँच सौ"),
    (99_999, "निन्यानवे हज़ार नौ सौ निन्यानवे"),
    (100_000, "एक लाख"),
    (10_000_000, "एक करोड़"),
    (
        999_999_999,
        "निन्यानवे करोड़ निन्यानवे लाख निन्यानवे हज़ार नौ सौ निन्यानवे",
    ),
]


@pytest.mark.parametrize("value, expected", INT_CASES)
def test_int_to_hindi(value: int, expected: str) -> None:
    assert int_to_hindi(value) == expected


def test_out_of_range_raises() -> None:
    with pytest.raises(ValueError):
        int_to_hindi(-1)
    with pytest.raises(ValueError):
        int_to_hindi(1_000_000_000)


def test_normalize_numbers_preserves_english_and_non_cardinals() -> None:
    assert normalize_numbers("Pay 2,50,000 now") == "Pay दो लाख पचास हज़ार now"
    assert normalize_numbers("Rate is 3.14 on 5/1") == "Rate is 3.14 on 5/1"
