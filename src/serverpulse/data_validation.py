"""Validation utilities for sampled numerical data."""

from dataclasses import dataclass
import math
from typing import Sequence


@dataclass(frozen=True)
class ValidationReport:
    """Summary of a validated time series."""

    record_count: int
    missing_indices: tuple[int, ...]
    time_steps: tuple[float, ...]
    equally_spaced: bool
    observed_min: float
    observed_max: float


def validate_series(
    times: Sequence[float],
    values: Sequence[float | None],
    *,
    allow_missing: bool = True,
    min_value: float | None = None,
    max_value: float | None = None,
) -> ValidationReport:
    """Validate a numerical time series without modifying its data."""

    if len(times) != len(values):
        raise ValueError("Times and values must have the same length.")

    if len(times) < 2:
        raise ValueError("At least two observations are required.")

    if min_value is not None and max_value is not None:
        if min_value > max_value:
            raise ValueError("min_value cannot exceed max_value.")

    numeric_times = []

    for index, time in enumerate(times):
        if isinstance(time, bool):
            raise ValueError(f"Invalid timestamp at index {index}.")

        try:
            numeric_time = float(time)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Non-numeric timestamp at index {index}."
            ) from exc

        if not math.isfinite(numeric_time):
            raise ValueError(f"Non-finite timestamp at index {index}.")

        numeric_times.append(numeric_time)

    for index in range(1, len(numeric_times)):
        if numeric_times[index] <= numeric_times[index - 1]:
            raise ValueError(
                "Timestamps must be strictly increasing "
                "without duplicates."
            )

    missing_indices = []
    observed_values = []

    for index, value in enumerate(values):

        if value is None:
            missing_indices.append(index)
            continue

        if isinstance(value, bool):
            raise ValueError(f"Invalid numeric value at index {index}.")

        try:
            numeric_value = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Non-numeric value at index {index}."
            ) from exc

        if not math.isfinite(numeric_value):
            raise ValueError(f"Non-finite value at index {index}.")

        if min_value is not None and numeric_value < min_value:
            raise ValueError(
                f"Value at index {index} is below the minimum."
            )

        if max_value is not None and numeric_value > max_value:
            raise ValueError(
                f"Value at index {index} exceeds the maximum."
            )

        observed_values.append(numeric_value)

    if missing_indices and not allow_missing:
        raise ValueError("Missing observations are not allowed.")

    if not observed_values:
        raise ValueError("At least one observed value is required.")

    time_steps = tuple(
        numeric_times[i + 1] - numeric_times[i]
        for i in range(len(numeric_times) - 1)
    )

    equally_spaced = all(
        math.isclose(
            step,
            time_steps[0],
            rel_tol=1e-9,
            abs_tol=1e-12,
        )
        for step in time_steps
    )

    return ValidationReport(
        record_count=len(times),
        missing_indices=tuple(missing_indices),
        time_steps=time_steps,
        equally_spaced=equally_spaced,
        observed_min=min(observed_values),
        observed_max=max(observed_values),
    )