import pytest
from serverpulse.data_validation import validate_series


def test_validation_reports_missing_data_and_spacing():
    report = validate_series(
        [0, 1, 2, 3],
        [2.0, 2.4, None, 3.1],
        allow_missing=True,
        min_value=0,
    )
    assert report.record_count == 4
    assert report.missing_indices == (2,)
    assert report.equally_spaced is True
    assert report.observed_min == 2.0
    assert report.observed_max == 3.1


def test_validation_rejects_unsorted_timestamps():
    with pytest.raises(ValueError):
        validate_series([0, 2, 1], [2.0, 2.5, 3.0])


def test_validation_rejects_duplicate_timestamps():
    with pytest.raises(ValueError):
        validate_series([0, 1, 1], [2.0, 2.5, 3.0])


def test_validation_rejects_length_mismatch():
    with pytest.raises(ValueError):
        validate_series([0, 1, 2], [2.0, 3.0])


def test_validation_rejects_negative_power():
    with pytest.raises(ValueError):
        validate_series([0, 1, 2], [2.0, -1.0, 3.0], min_value=0)


def test_validation_can_disallow_missing_values():
    with pytest.raises(ValueError):
        validate_series(
            [0, 1, 2],
            [2.0, None, 3.0],
            allow_missing=False,
        )


def test_validation_rejects_non_finite_values():
    with pytest.raises(ValueError):
        validate_series(
            [0, 1, 2],
            [2.0, float("nan"), 3.0],
        )
