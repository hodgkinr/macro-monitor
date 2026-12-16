"""Small pure functions for normalized market observations."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from math import isfinite


def _number(value: float | int | None) -> float | None:
    if value is None:
        return None
    result = float(value)
    return result if isfinite(result) else None


def absolute_change(current: float | None, previous: float | None) -> float | None:
    """Return current minus previous, or None if either value is unavailable."""
    current, previous = _number(current), _number(previous)
    return None if current is None or previous is None else current - previous


def percentage_change(current: float | None, previous: float | None) -> float | None:
    """Return percentage change; undefined when the baseline is zero."""
    current, previous = _number(current), _number(previous)
    if current is None or previous is None or previous == 0:
        return None
    return (current - previous) / abs(previous) * 100


def basis_point_change(current_percent: float | None, previous_percent: float | None) -> float | None:
    """Change between percentage-point yields, expressed in basis points."""
    change = absolute_change(current_percent, previous_percent)
    return None if change is None else change * 100


def session_lookback(values: Sequence[float | None], sessions: int) -> float | None:
    """Select the value N trading observations before the latest value."""
    if sessions < 0:
        raise ValueError("sessions must be non-negative")
    index = len(values) - 1 - sessions
    return _number(values[index]) if index >= 0 else None


def is_stale(observation_date: date, today: date, max_age_days: int) -> bool:
    """Return whether an observation exceeds its source-specific age limit."""
    if max_age_days < 0:
        raise ValueError("max_age_days must be non-negative")
    return (today - observation_date).days > max_age_days


def synchronized_ratio(
    numerator: Sequence[tuple[date, float]], denominator: Sequence[tuple[date, float]]
) -> list[tuple[date, float]]:
    """Calculate ratios only on dates present in both series with valid values."""
    left: dict[date, float | None] = {}
    right: dict[date, float | None] = {}
    for day, value in numerator:
        if day in left:
            raise ValueError(f"Duplicate numerator observation: {day}")
        left[day] = _number(value)
    for day, value in denominator:
        if day in right:
            raise ValueError(f"Duplicate denominator observation: {day}")
        right[day] = _number(value)
    output = []
    for day in sorted(left.keys() & right.keys()):
        a, b = left[day], right[day]
        if a is not None and b is not None and a > 0 and b > 0:
            output.append((day, a / b))
    return output


def normalize_to_100(values: Sequence[float | None]) -> list[float | None]:
    """Normalize finite observations to the first valid non-zero value."""
    baseline = next((_number(v) for v in values if _number(v) not in (None, 0)), None)
    if baseline is None:
        return [None for _ in values]
    return [None if (v := _number(value)) is None else v / baseline * 100 for value in values]
