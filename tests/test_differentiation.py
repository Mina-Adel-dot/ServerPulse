import pytest

from serverpulse.differentiation import (
    forward_diff,
    backward_diff,
    central_diff,
    differentiate_at_index,
)


def test_forward_difference():
    assert forward_diff(42, 50, 1) == pytest.approx(8.0)


def test_backward_difference():
    assert backward_diff(42, 50, 1) == pytest.approx(8.0)


def test_central_difference():
    assert central_diff(42, 61, 1) == pytest.approx(9.5)


def test_central_difference_matches_queue_dataset():
    result = differentiate_at_index(
        [4, 5, 6],
        [42, 50, 61],
        1,
        method="central",
    )

    assert result == pytest.approx(9.5)


def test_nonuniform_central_difference():
    result = differentiate_at_index(
        [0, 1, 3],
        [0, 1, 9],
        1,
        method="central",
    )

    # The underlying function is y = t^2.
    # Its exact derivative at t=1 is 2.
    assert result == pytest.approx(2.0)


def test_central_difference_rejects_endpoint():
    with pytest.raises(ValueError):
        differentiate_at_index(
            [0, 1, 2],
            [10, 15, 20],
            0,
            method="central",
        )


def test_forward_difference_rejects_zero_step():
    with pytest.raises(ValueError):
        forward_diff(10, 20, 0)


def test_differentiation_rejects_missing_values():
    with pytest.raises(ValueError):
        differentiate_at_index(
            [0, 1, 2],
            [10, None, 20],
            1,
        )