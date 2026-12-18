import pytest

from serverpulse.error_analysis import (
    calculate_error,
    compare_decay_solvers,
)


def test_calculate_absolute_and_relative_error():
    result = calculate_error(10, 8)

    assert result.absolute_error == pytest.approx(2)
    assert result.relative_error == pytest.approx(0.2)
    assert result.percentage_error == pytest.approx(20)


def test_relative_error_is_undefined_for_zero_reference():
    result = calculate_error(0, 2)

    assert result.absolute_error == pytest.approx(2)
    assert result.relative_error is None
    assert result.percentage_error is None


def test_euler_one_step_error():
    records = compare_decay_solvers(
        [1],
        methods=["euler"],
    )

    assert len(records) == 1
    assert records[0].approximation == pytest.approx(80)
    assert records[0].absolute_error == pytest.approx(1.87307530779819)


def test_rk4_one_step_error():
    records = compare_decay_solvers(
        [1],
        methods=["rk4"],
    )

    assert len(records) == 1
    assert records[0].approximation == pytest.approx(
        81.87333333333333
    )

    assert records[0].absolute_error == pytest.approx(
        0.00025802553514,
        abs=1e-10,
    )


def test_comparison_generates_all_requested_records():
    records = compare_decay_solvers(
        [1.0, 0.5, 0.25],
        methods=["euler", "rk4"],
    )

    assert len(records) == 6
    assert sum(r.method == "euler" for r in records) == 3
    assert sum(r.method == "rk4" for r in records) == 3


def test_rk4_error_decreases_with_smaller_step():
    records = compare_decay_solvers(
        [1.0, 0.5, 0.25, 0.1],
        methods=["rk4"],
    )

    errors = [record.absolute_error for record in records]

    assert all(
        errors[index + 1] < errors[index]
        for index in range(len(errors) - 1)
    )


def test_euler_error_decreases_with_smaller_step():
    records = compare_decay_solvers(
        [1.0, 0.5, 0.25, 0.1],
        methods=["euler"],
    )

    errors = [record.absolute_error for record in records]

    assert all(
        errors[index + 1] < errors[index]
        for index in range(len(errors) - 1)
    )


def test_comparison_rejects_invalid_step_size():
    with pytest.raises(ValueError):
        compare_decay_solvers([1, 0])


def test_comparison_rejects_invalid_method():
    with pytest.raises(ValueError):
        compare_decay_solvers([0.1], methods=["invalid"])


def test_comparison_rejects_empty_steps():
    with pytest.raises(ValueError):
        compare_decay_solvers([])


def test_comparison_rejects_invalid_duration():
    with pytest.raises(ValueError):
        compare_decay_solvers([0.1], duration=0)