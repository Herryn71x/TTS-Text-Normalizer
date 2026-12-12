"""Tests for dates, times, and fractions normalization.

Please verify each expected Devanagari string.
"""

import pytest

from vaani_tn.dates_times import normalize_dates_times

DATE_TIME_CASES = [
    ("EMI due on 5/1", "EMI due on पाँच जनवरी"),
    ("Pay till 29/02", "Pay till उनतीस फ़रवरी"),
    ("Valid from 01-12", "Valid from एक दिसंबर"),
    ("Date 15/08/2026", "Date पंद्रह अगस्त दो हज़ार छब्बीस"),
    ("Start 01/01/2000", "Start एक जनवरी दो हज़ार"),
    ("Leap 29-02-2024", "Leap उनतीस फ़रवरी दो हज़ार चौबीस"),
    ("Add 1/2 cup", "Add एक बटा दो cup"),
    ("Pay 3/4 now", "Pay तीन बटा चार now"),
    ("Call at 10:30 AM", "Call at सुबह दस बजकर तीस मिनट"),
    ("Meeting at 10:00 AM", "Meeting at सुबह दस बजे"),
    ("Noon 12:00 PM", "Noon दोपहर बारह बजे"),
    ("Midnight 12:30 AM", "Midnight रात बारह बजकर तीस मिनट"),
    ("Due at 4:15 PM", "Due at शाम चार बजकर पंद्रह मिनट"),
    ("Dinner 8:05 PM", "Dinner रात आठ बजकर पाँच मिनट"),
    ("End at 5:00 PM.", "End at शाम पाँच बजे."),
    ("Start at 9:00 A.M. sharp", "Start at सुबह नौ बजे sharp"),
    ("Slot 14:30", "Slot चौदह बजकर तीस मिनट"),
    ("Night 00:15", "Night शून्य बजकर पंद्रह मिनट"),
]


@pytest.mark.parametrize("text, expected", DATE_TIME_CASES)
def test_normalize_dates_times(text: str, expected: str) -> None:
    assert normalize_dates_times(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "due on 31/02",
        "30/02/2026",
        "29-02-2025",
        "25:99",
        "1/0",
    ],
)
def test_invalid_dates_and_times_are_preserved(text: str) -> None:
    assert normalize_dates_times(text) == text
