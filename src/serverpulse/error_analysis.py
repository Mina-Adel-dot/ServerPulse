"""Error measurement and convergence analysis."""

import math
from dataclasses import dataclass
from collections.abc import Sequence

from serverpulse.ode_solvers import solve_ode, exact_decay


@dataclass(frozen=True)
class ErrorMetrics:
    absolute_error: float
    relative_error: float | None
    percentage_error: float | None


@dataclass(frozen=True)
class SolverErrorRecord:
    method: str
    step_size: float
    steps: int
    approximation: float
    exact_value: float
    absolute_error: float
    relative_error_percent: float | None


def _finite_number(value: float, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be numeric.")

    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric.") from exc

    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite.")

    return result


def calculate_error(
    reference: float,
    approximation: float,
) -> ErrorMetrics:
    """Calculate absolute, relative, and percentage errors."""

    reference = _finite_number(reference, "Reference")
    approximation = _finite_number(approximation, "Approximation")

    absolute = abs(reference - approximation)

    if reference == 0:
        relative = None
        percentage = None
    else:
        relative = absolute / abs(reference)
        percentage = relative * 100.0

    return ErrorMetrics(
        absolute_error=absolute,
        relative_error=relative,
        percentage_error=percentage,
    )


def compare_decay_solvers(
    step_sizes: Sequence[float],
    *,
    initial_value: float = 100.0,
    decay_rate: float = 0.2,
    duration: float = 1.0,
    methods: Sequence[str] = ("euler", "rk4"),
) -> list[SolverErrorRecord]:
    """Compare Euler and RK4 against the exact decay solution."""

    initial_value = _finite_number(initial_value, "Initial value")
    decay_rate = _finite_number(decay_rate, "Decay rate")
    duration = _finite_number(duration, "Duration")

    if initial_value < 0:
        raise ValueError("Initial value cannot be negative.")

    if decay_rate < 0:
        raise ValueError("Decay rate cannot be negative.")

    if duration <= 0:
        raise ValueError("Duration must be positive.")

    if not step_sizes:
        raise ValueError("At least one step size is required.")

    if not methods:
        raise ValueError("At least one solver method is required.")

    normalized_steps = [
        _finite_number(step, "Step size")
        for step in step_sizes
    ]

    if any(step <= 0 for step in normalized_steps):
        raise ValueError("All step sizes must be positive.")

    if any(method not in {"euler", "rk4"} for method in methods):
        raise ValueError("Methods must be euler or rk4.")

    def decay_model(t: float, y: float) -> float:
        return -decay_rate * y

    exact_value = exact_decay(
        duration,
        initial_value,
        decay_rate,
    )

    records = []

    for method in methods:
        for step_size in normalized_steps:

            trajectory = solve_ode(
                decay_model,
                0.0,
                initial_value,
                duration,
                step_size,
                method=method,
            )

            approximation = trajectory[-1][1]

            errors = calculate_error(
                exact_value,
                approximation,
            )

            records.append(
                SolverErrorRecord(
                    method=method,
                    step_size=step_size,
                    steps=len(trajectory) - 1,
                    approximation=approximation,
                    exact_value=exact_value,
                    absolute_error=errors.absolute_error,
                    relative_error_percent=errors.percentage_error,
                )
            )

    return records