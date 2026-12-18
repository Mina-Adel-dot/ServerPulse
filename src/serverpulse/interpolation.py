"""Interpolation methods for missing numerical observations."""

from dataclasses import dataclass
import math
from typing import Sequence

from serverpulse.data_validation import validate_series


@dataclass(frozen=True)
class InterpolationResult:
    """Result of estimating one missing observation."""

    index: int
    time: float
    estimated_value: float
    left_index: int
    right_index: int
    method: str


def linear_interp(
    t1: float,
    y1: float,
    t2: float,
    y2: float,
    t: float,
) -> float:
    """Estimate y at t using linear interpolation."""

    inputs = (t1, y1, t2, y2, t)

    if not all(math.isfinite(float(value)) for value in inputs):
        raise ValueError("Interpolation inputs must be finite.")

    if t2 <= t1:
        raise ValueError("The second timestamp must exceed the first.")

    if not t1 <= t <= t2:
        raise ValueError("Target time must lie between the two samples.")

    fraction = (t - t1) / (t2 - t1)

    return y1 + (y2 - y1) * fraction


def interpolate_missing_at_index(
    times: Sequence[float],
    values: Sequence[float | None],
    index: int,
) -> InterpolationResult:
    """Estimate one interior missing value from adjacent observations.

    The original input sequence is never modified.
    """

    validate_series(times, values, allow_missing=True)

    if index < 0 or index >= len(values):
        raise IndexError("Missing-value index is out of range.")

    if values[index] is not None:
        raise ValueError("The selected observation is not missing.")

    if index == 0 or index == len(values) - 1:
        raise ValueError(
            "Cannot interpolate an endpoint without two neighbors."
        )

    left_index = index - 1
    right_index = index + 1

    left_value = values[left_index]
    right_value = values[right_index]

    if left_value is None or right_value is None:
        raise ValueError(
            "Both neighboring observations must be available."
        )

    estimated_value = linear_interp(
        float(times[left_index]),
        float(left_value),
        float(times[right_index]),
        float(right_value),
        float(times[index]),
    )

    return InterpolationResult(
        index=index,
        time=float(times[index]),
        estimated_value=estimated_value,
        left_index=left_index,
        right_index=right_index,
        method="Linear Interpolation",
    )