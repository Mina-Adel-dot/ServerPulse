"""Numerical solvers for first-order ordinary differential equations."""

import math
from collections.abc import Callable


ODEFunction = Callable[[float, float], float]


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


def _evaluate(function: ODEFunction, t: float, y: float) -> float:
    if not callable(function):
        raise ValueError("The ODE function must be callable.")

    return _finite_number(function(t, y), "Derivative")


def euler_step(
    function: ODEFunction,
    t: float,
    y: float,
    h: float,
) -> tuple[float, float]:

    t = _finite_number(t, "Time")
    y = _finite_number(y, "State")
    h = _finite_number(h, "Step size")

    if h <= 0:
        raise ValueError("Step size must be positive.")

    next_t = t + h
    next_y = y + h * _evaluate(function, t, y)

    return (
        _finite_number(next_t, "Next time"),
        _finite_number(next_y, "Next state"),
    )


def rk4_step(
    function: ODEFunction,
    t: float,
    y: float,
    h: float,
) -> tuple[float, float]:

    t = _finite_number(t, "Time")
    y = _finite_number(y, "State")
    h = _finite_number(h, "Step size")

    if h <= 0:
        raise ValueError("Step size must be positive.")

    k1 = _evaluate(function, t, y)

    k2 = _evaluate(
        function,
        t + h / 2,
        y + h * k1 / 2,
    )

    k3 = _evaluate(
        function,
        t + h / 2,
        y + h * k2 / 2,
    )

    k4 = _evaluate(
        function,
        t + h,
        y + h * k3,
    )

    next_y = y + h * (k1 + 2*k2 + 2*k3 + k4) / 6
    next_t = t + h

    return (
        _finite_number(next_t, "Next time"),
        _finite_number(next_y, "Next state"),
    )


def solve_ode(
    function: ODEFunction,
    t_start: float,
    y_start: float,
    t_end: float,
    step_size: float,
    method: str = "rk4",
) -> list[tuple[float, float]]:

    t_start = _finite_number(t_start, "Start time")
    y_start = _finite_number(y_start, "Initial state")
    t_end = _finite_number(t_end, "End time")
    step_size = _finite_number(step_size, "Step size")

    if t_end <= t_start:
        raise ValueError("End time must exceed start time.")

    if step_size <= 0:
        raise ValueError("Step size must be positive.")

    if method not in {"euler", "rk4"}:
        raise ValueError("Method must be euler or rk4.")

    if not callable(function):
        raise ValueError("The ODE function must be callable.")

    estimated_steps = math.ceil(
        (t_end - t_start) / step_size
    )

    if estimated_steps > 1_000_000:
        raise ValueError("Requested simulation has too many steps.")

    trajectory = [(t_start, y_start)]
    current_t = t_start
    current_y = y_start

    step_function = euler_step if method == "euler" else rk4_step

    for _ in range(estimated_steps):
        remaining = t_end - current_t
        current_h = min(step_size, remaining)

        if current_h <= 0:
            break

        next_t, next_y = step_function(
            function,
            current_t,
            current_y,
            current_h,
        )

        if next_t <= current_t:
            raise ValueError("Step size is too small to advance time.")

        if math.isclose(
            next_t,
            t_end,
            rel_tol=0.0,
            abs_tol=1e-12,
        ):
            next_t = t_end

        trajectory.append((next_t, next_y))
        current_t = next_t
        current_y = next_y

    if current_t != t_end:
        raise RuntimeError("Solver did not reach the requested end time.")

    return trajectory


def exact_decay(
    t: float,
    initial_value: float = 100.0,
    decay_rate: float = 0.2,
) -> float:

    t = _finite_number(t, "Time")
    initial_value = _finite_number(initial_value, "Initial value")
    decay_rate = _finite_number(decay_rate, "Decay rate")

    if t < 0:
        raise ValueError("Time cannot be negative.")

    if initial_value < 0 or decay_rate < 0:
        raise ValueError("Initial value and decay rate cannot be negative.")

    return initial_value * math.exp(-decay_rate * t)