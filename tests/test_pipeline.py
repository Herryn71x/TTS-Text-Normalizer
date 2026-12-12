"""End-to-end tests for ordered pipeline execution and span protection."""

import pytest

from vaani_tn.pipeline import normalize, normalize_with_trace

PIPELINE_CASES = [
    (
        "Loan ₹1.5 lakh at 12.5% for 2 years",
        "Loan 1.5 लाख रुपये at बारह दशमलव पाँच प्रतिशत for दो years",
    ),
    (
        "EMI ₹2,500 due on 5/1 at 10:30 AM, pay 1/2 now",
        "ई एम आई दो हज़ार पाँच सौ रुपये due on पाँच जनवरी at सुबह दस बजकर तीस मिनट, pay एक बटा दो now",
    ),
    (
        "Dear customer, EMI ₹12,500 due on 15/08/2026 before 5:00 PM.",
        "Dear customer, ई एम आई बारह हज़ार पाँच सौ रुपये due on पंद्रह अगस्त दो हज़ार छब्बीस before शाम पाँच बजे.",
    ),
    (
        "Loan ₹2.5 lakh at 9.25% on A/c XXXX5678",
        "Loan 2.5 लाख रुपये at नौ दशमलव दो पाँच प्रतिशत on A/c XXXX5678",
    ),
    (
        "OTP 654321 valid till 11:45 PM, call 1800-123-4567",
        "ओ टी पी 654321 valid till रात ग्यारह बजकर पैंतालीस मिनट, call 1800-123-4567",
    ),
    (
        "Check due on 31/02 or pay ₹500",
        "Check due on 31/02 or pay पाँच सौ रुपये",
    ),
    (
        "Pay 1/2 of ₹1,000 by 5/1",
        "Pay एक बटा दो of एक हज़ार रुपये by पाँच जनवरी",
    ),
    (
        "Please visit the branch tomorrow",
        "Please visit the branch tomorrow",
    ),
    (
        "Ref 1000000000",
        "Ref 1000000000",
    ),
]


@pytest.mark.parametrize("text, expected", PIPELINE_CASES)
def test_pipeline_end_to_end(text: str, expected: str) -> None:
    assert normalize(text) == expected


def test_pipeline_trace_records_rule_order() -> None:
    normalized, trace = normalize_with_trace("Pay ₹2,500 in 2 parts")
    assert normalized == "Pay दो हज़ार पाँच सौ रुपये in दो parts"
    assert [(e.rule, e.source) for e in trace] == [
        ("currency", "₹2,500"),
        ("numbers", "2"),
    ]
