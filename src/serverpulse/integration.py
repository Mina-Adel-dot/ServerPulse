"""Numerical integration methods."""

from typing import Sequence

from serverpulse.data_validation import validate_series


def trapz_total(
    x: Sequence[float],
    y: Sequence[float | None],
) -> float:
    """Calculate the total using the composite trapezoidal rule.

    Nonuniform time intervals are supported.
    Missing observations are rejected.
    """

    validate_series(
        x,
        y,
        allow_missing=False,
    )

    numeric_x = [float(value) for value in x]
    numeric_y = [float(value) for value in y]

    total = 0.0

    for index in range(len(numeric_x) - 1):
        width = numeric_x[index + 1] - numeric_x[index]

        average_height = (
            numeric_y[index] + numeric_y[index + 1]
        ) / 2.0

        total += width * average_height

    return total