"""Finite-difference methods for numerical differentiation."""

import math
from typing import Sequence

from serverpulse.data_validation import validate_series


def _finite_number(value: float, name: str) -> float:
    """Convert a value to a finite float."""

    if isinstance(value, bool):
        raise ValueError(f"{name} must be a numeric value.")

    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric.") from exc

    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite.")

    return result


def _positive_step(h: float) -> float:
    """Validate a positive finite step size."""

    step = _finite_number(h, "Step size")

    if step <= 0:
        raise ValueError("Step size must be greater than zero.")

    return step


def forward_diff(y0: float, y1: float, h: float) -> float:
    """Estimate the derivative using the forward difference."""

    y0 = _finite_number(y0, "y0")
    y1 = _finite_number(y1, "y1")
    step = _positive_step(h)

    return (y1 - y0) / step


def backward_diff(
    y_previous: float,
    y_current: float,
    h: float,
) -> float:
    """Estimate the derivative using the backward difference."""

    y_previous = _finite_number(y_previous, "Previous value")
    y_current = _finite_number(y_current, "Current value")
    step = _positive_step(h)

    return (y_current - y_previous) / step


def central_diff(
    y_previous: float,
    y_next: float,
    h: float,
) -> float:
    """Estimate the derivative using the central difference."""

    y_previous = _finite_number(y_previous, "Previous value")
    y_next = _finite_number(y_next, "Next value")
    step = _positive_step(h)

    return (y_next - y_previous) / (2.0 * step)


def differentiate_at_index(
    times: Sequence[float],
    values: Sequence[float | None],
    index: int,
    method: str = "central",
) -> float:
    """Estimate the derivative at one sampled observation.

    The timestamps must be strictly increasing and all values
    must be present.

    For nonuniform central samples, a three-point formula is used.
    """

    validate_series(
        times,
        values,
        allow_missing=False,
    )

    if isinstance(index, bool) or not isinstance(index, int):
        raise ValueError("Index must be an integer.")

    if index < 0 or index >= len(times):
        raise IndexError("Index is out of range.")

    if method not in {"forward", "backward", "central"}:
        raise ValueError(
            "Method must be forward, backward, or central."
        )

    numeric_times = [float(value) for value in times]
    numeric_values = [float(value) for value in values]

    if method == "forward":
        if index == len(times) - 1:
            raise ValueError(
                "Forward difference requires a following observation."
            )

        h = numeric_times[index + 1] - numeric_times[index]

        return forward_diff(
            numeric_values[index],
            numeric_values[index + 1],
            h,
        )

    if method == "backward":
        if index == 0:
            raise ValueError(
                "Backward difference requires a previous observation."
            )

        h = numeric_times[index] - numeric_times[index - 1]

        return backward_diff(
            numeric_values[index - 1],
            numeric_values[index],
            h,
        )

    if index == 0 or index == len(times) - 1:
        raise ValueError(
            "Central difference requires observations on both sides."
        )

    h_previous = numeric_times[index] - numeric_times[index - 1]
    h_next = numeric_times[index + 1] - numeric_times[index]

    y_previous = numeric_values[index - 1]
    y_current = numeric_values[index]
    y_next = numeric_values[index + 1]

    if math.isclose(
        h_previous,
        h_next,
        rel_tol=1e-9,
        abs_tol=1e-12,
    ):
        return central_diff(
            y_previous,
            y_next,
            h_previous,
        )

    # Three-point derivative for nonuniform time intervals.
    coefficient_previous = (
        -h_next / (h_previous * (h_previous + h_next))
    )

    coefficient_current = (
        (h_next - h_previous) / (h_previous * h_next)
    )

    coefficient_next = (
        h_previous / (h_next * (h_previous + h_next))
    )

    return (
        coefficient_previous * y_previous
        + coefficient_current * y_current
        + coefficient_next * y_next
    )