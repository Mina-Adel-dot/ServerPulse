import pytest
from serverpulse.interpolation import (
    linear_interp,
    interpolate_missing_at_index,
)


def test_linear_interpolation_matches_lecture_example():
    result = linear_interp(2, 120, 4, 180, 3)
    assert result == pytest.approx(150.0)


def test_interpolation_estimates_server_power_gap():
    times = [0, 1, 2, 3]
    values = [2.0, 2.4, None, 3.1]

    result = interpolate_missing_at_index(times, values, 2)

    assert result.estimated_value == pytest.approx(2.75)
    assert result.time == 2.0
    assert result.left_index == 1
    assert result.right_index == 3
    assert values[2] is None


def test_linear_interpolation_rejects_extrapolation():
    with pytest.raises(ValueError):
        linear_interp(1, 2.0, 3, 3.0, 4)


def test_missing_value_at_edge_cannot_be_interpolated():
    with pytest.raises(ValueError):
        interpolate_missing_at_index(
            [0, 1, 2],
            [None, 2.0, 3.0],
            0,
        )


def test_missing_value_requires_two_observed_neighbors():
    with pytest.raises(ValueError):
        interpolate_missing_at_index(
            [0, 1, 2, 3],
            [2.0, None, None, 3.0],
            1,
        )
