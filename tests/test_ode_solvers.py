import pytest

from serverpulse.ode_solvers import (
    euler_step,
    rk4_step,
    solve_ode,
    exact_decay,
)


def queue_decay(t, q):
    return -0.2 * q


def test_euler_step():
    next_t, next_q = euler_step(queue_decay, 0, 100, 1)
    assert next_t == pytest.approx(1)
    assert next_q == pytest.approx(80)


def test_rk4_step():
    next_t, next_q = rk4_step(queue_decay, 0, 100, 1)
    assert next_t == pytest.approx(1)
    assert next_q == pytest.approx(81.87333333333333)


def test_exact_decay():
    assert exact_decay(1) == pytest.approx(81.87307530779819)


def test_rk4_is_more_accurate_than_euler():
    exact = exact_decay(1)

    _, euler_value = euler_step(queue_decay, 0, 100, 1)
    _, rk4_value = rk4_step(queue_decay, 0, 100, 1)

    assert abs(exact - rk4_value) < abs(exact - euler_value)


def test_euler_trajectory():
    result = solve_ode(
        queue_decay, 0, 100, 1, 0.5, method="euler"
    )

    assert len(result) == 3
    assert result[-1][1] == pytest.approx(81)


def test_rk4_trajectory():
    result = solve_ode(
        queue_decay, 0, 100, 1, 1, method="rk4"
    )

    assert result[-1][0] == 1
    assert result[-1][1] == pytest.approx(81.87333333333333)


def test_solver_shortens_last_step():
    result = solve_ode(
        queue_decay, 0, 100, 1, 0.3, method="rk4"
    )

    assert len(result) == 5
    assert result[-1][0] == 1


def test_rk4_converges_with_smaller_step():
    exact = exact_decay(1)

    coarse = solve_ode(
        queue_decay, 0, 100, 1, 1, method="rk4"
    )[-1][1]

    fine = solve_ode(
        queue_decay, 0, 100, 1, 0.5, method="rk4"
    )[-1][1]

    assert abs(exact - fine) < abs(exact - coarse)


def test_zero_step_is_rejected():
    with pytest.raises(ValueError):
        euler_step(queue_decay, 0, 100, 0)


def test_invalid_method_is_rejected():
    with pytest.raises(ValueError):
        solve_ode(queue_decay, 0, 100, 1, 0.1, method="invalid")


def test_backward_time_interval_is_rejected():
    with pytest.raises(ValueError):
        solve_ode(queue_decay, 1, 100, 0, 0.1)


def test_negative_exact_time_is_rejected():
    with pytest.raises(ValueError):
        exact_decay(-1)