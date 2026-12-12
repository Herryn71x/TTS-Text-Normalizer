"""Shared span-protected rule execution engine."""

from dataclasses import dataclass
import re
from typing import Callable

ReplacerResult = str | tuple[str, str] | None
Replacer = Callable[[re.Match[str]], ReplacerResult]


@dataclass(frozen=True)
class Rule:
    """A single named normalization rule applied in pipeline order."""

    name: str
    pattern: re.Pattern[str]
    replacer: Replacer


@dataclass(frozen=True)
class _Segment:
    """Internal text chunk tracking whether a higher-priority rule already claimed it."""

    text: str
    normalized: bool


@dataclass(frozen=True)
class TraceEvent:
    """Record of one rule firing during normalization."""

    rule: str
    source: str
    output: str


def _apply_rule_to_segment(
    segment: _Segment,
    rule: Rule,
    trace: list[TraceEvent],
) -> list[_Segment]:
    if segment.normalized:
        return [segment]

    output: list[_Segment] = []
    cursor = 0
    for match in rule.pattern.finditer(segment.text):
        start, end = match.span()
        if start > cursor:
            output.append(_Segment(segment.text[cursor:start], normalized=False))

        source = match.group(0)
        replacement = rule.replacer(match)
        if replacement is None:
            output.append(_Segment(source, normalized=False))
        elif isinstance(replacement, tuple):
            # Allows entity rules to leave a leading cue (e.g. "OTP ") unlocked
            # for downstream abbreviation rules while locking the digits.
            unlocked_prefix, locked_value = replacement
            if unlocked_prefix:
                output.append(_Segment(unlocked_prefix, normalized=False))
            output.append(_Segment(locked_value, normalized=True))
        else:
            output.append(_Segment(replacement, normalized=True))
            if replacement != source:
                trace.append(TraceEvent(rule.name, source, replacement))
        cursor = end

    if cursor < len(segment.text):
        output.append(_Segment(segment.text[cursor:], normalized=False))

    return output


def run_rules(
    text: str,
    rules: tuple[Rule, ...],
) -> tuple[str, list[TraceEvent]]:
    """Run rules in order with span protection and return (text, trace_events)."""
    segments = [_Segment(text, normalized=False)]
    trace: list[TraceEvent] = []

    for rule in rules:
        next_segments: list[_Segment] = []
        for segment in segments:
            next_segments.extend(_apply_rule_to_segment(segment, rule, trace))
        segments = next_segments

    return "".join(seg.text for seg in segments), trace
