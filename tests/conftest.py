"""Pytest plugin hooks to report pass rate per test category."""

from collections import defaultdict
from pathlib import Path

import pytest

_CATEGORY_STATS: dict[str, dict[str, int]] = defaultdict(
    lambda: {"passed": 0, "failed": 0, "skipped": 0}
)


def _category_from_nodeid(nodeid: str) -> str:
    file_part = nodeid.split("::", 1)[0]
    stem = Path(file_part).stem
    return stem.removeprefix("test_")


def pytest_sessionstart(session: pytest.Session) -> None:
    _CATEGORY_STATS.clear()


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    category = _category_from_nodeid(report.nodeid)
    if report.when == "call":
        if report.passed:
            _CATEGORY_STATS[category]["passed"] += 1
        elif report.failed:
            _CATEGORY_STATS[category]["failed"] += 1
        elif report.skipped:
            _CATEGORY_STATS[category]["skipped"] += 1
    elif report.when == "setup" and report.failed:
        _CATEGORY_STATS[category]["failed"] += 1
    elif report.when == "setup" and report.skipped:
        _CATEGORY_STATS[category]["skipped"] += 1


def pytest_terminal_summary(
    terminalreporter: pytest.TerminalReporter,
    exitstatus: int,
    config: pytest.Config,
) -> None:
    if not _CATEGORY_STATS:
        return

    terminalreporter.write_sep("=", "Pass Rate per Category")
    terminalreporter.write_line(
        f"{'Category':<16} {'Passed':>6} {'Failed':>6} {'Total':>6} {'Pass Rate':>10}"
    )
    terminalreporter.write_line("-" * 48)

    grand_passed = 0
    grand_failed = 0
    for category in sorted(_CATEGORY_STATS):
        counts = _CATEGORY_STATS[category]
        passed = counts["passed"]
        failed = counts["failed"]
        total = passed + failed
        rate = (passed / total * 100.0) if total else 0.0
        grand_passed += passed
        grand_failed += failed
        terminalreporter.write_line(
            f"{category:<16} {passed:>6} {failed:>6} {total:>6} {rate:>9.1f}%"
        )

    grand_total = grand_passed + grand_failed
    grand_rate = (grand_passed / grand_total * 100.0) if grand_total else 0.0
    terminalreporter.write_line("-" * 48)
    terminalreporter.write_line(
        f"{'TOTAL':<16} {grand_passed:>6} {grand_failed:>6} {grand_total:>6} {grand_rate:>9.1f}%"
    )
