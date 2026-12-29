"""Incrementally read the first two timestamps of a grounding answer.

The parser has no model, duration, GT, or validity filter. A reversed interval
still has two readable endpoints. Each call consumes one decoded token, so a
caller can use the exact current token-ID prefix as the identity of a group.
"""
from __future__ import annotations

import re
from functools import lru_cache
from typing import NamedTuple


class State(NamedTuple):
    start: float | None = None
    pair: tuple[float, float] | None = None
    invalid: bool = False
    # An event on this edge only. A decimal start usually produces two nested
    # groups, one on the dot and one on the first digit after the dot.
    group: str | None = None
    number: str = ""
    reading_end: bool = False
    between: str = ""


ROOT = State()
_EOS = frozenset(("", "<|im_end|>", "<|endoftext|>", "#151645", "#151643"))
_NORMALIZE = str.maketrans("–—−－：．", "----:.")
_NEW_START = re.compile(r"\b(?:event happens in|between|from|starts?(?: at)?)\s*[:=]?\s*$")
_UNIT = re.compile(r"\s*(hours?|hrs?|minutes?|mins?)\b", re.I)
_SEPARATOR = re.compile(r"[-~,\[(]|\b(?:to|and|through|until|end(?:s)?)\b")


@lru_cache(maxsize=8192)
def _seconds(number: str) -> float:
    """Decimal seconds or [HH:]MM:SS, with truncation in integer tenths."""
    whole, _, fraction = number.lstrip("+-").partition(".")
    fields = whole.split(":")
    value = int(fields[0] or "0")
    for field in fields[1:]:
        if not 1 <= len(field) <= 2 or int(field) >= 60:
            raise ValueError("Invalid clock field")
        value = 60 * value + int(field)
    tenths = 10 * value + int(fraction[:1] or "0")
    return (-tenths if number.startswith("-") else tenths) / 10


@lru_cache(maxsize=131072)
def advance(state: State, piece: str) -> State:
    """Read a decoded token, including the literal Qwen stop token or empty EOS.

    Stop on the first end tenth or on a delimiter/EOS after an integer end.
    Later tokens under historical expanded nodes cannot change that result.
    Incomplete text (including prose before a timestamp) stays unresolved.
    """
    if state.pair is not None or state.invalid:
        return state if state.group is None else state._replace(group=None)
    eos = piece in _EOS
    start, number = state.start, state.number
    reading_end, between = state.reading_end, state.between
    group = None
    token = " " if eos else piece.translate(_NORMALIZE)
    for index, ch in enumerate(token):
        if ch.isdecimal():
            if reading_end and between and _NEW_START.search(between):
                # A numbered preamble can precede the actual grounding clause.
                reading_end, start = False, None
            between = ""
            if number.endswith("."):
                number += ch
                try:
                    value = _seconds(number)
                except (ValueError, OverflowError):
                    return State(start, invalid=True, group=group)
                if reading_end:
                    return State(start, (start, value), group=group)
                start, group = value, "tenth"
            elif "." not in number:
                number += ch
                if len(number) > 320:
                    return State(start, invalid=True, group=group)
            # Further start decimals stay on this token path, in the same bin.
            continue
        if ch == ":" and number and number[-1].isdecimal() and "." not in number:
            if number.count(":") == 2:
                return State(start, invalid=True, group=group)
            number += ":"
            continue
        if ch == "." and "." not in number and not number.endswith(":"):
            if number and number[-1].isdecimal() and not reading_end:
                group = "integer"
            number += "."
            continue
        if number.endswith(":") and not eos and number.count(":") == 1 and ch.isspace():
            # A numbered bullet such as "1: The event ..." is not a clock.
            number = ""
        if number and number.lstrip("+-") not in ("", "."):
            try:
                value = _seconds(number)
            except (ValueError, OverflowError):
                return State(start, invalid=True, group=group)
            # Honor an explicit unit on the delimiter token itself. A later
            # suffix cannot reinterpret an endpoint already fixed at a tenth.
            if "." not in number and ":" not in number:
                unit = _UNIT.match(token, index)
                if unit:
                    value *= 3600 if unit[1].lower().startswith("h") else 60
            if reading_end:
                return State(start, (start, value), group=group)
            if "." not in number:
                group = "integer"
            start, reading_end = value, True
        number = ""
        if ch in "+-" and (not reading_end or ch == "+" or _SEPARATOR.search(between)):
            number = ch
        elif reading_end:
            between = (between + ch.lower())[-32:]
    if eos:
        return State(start, invalid=True, group=group)
    return State(start, group=group, number=number, reading_end=reading_end, between=between)
