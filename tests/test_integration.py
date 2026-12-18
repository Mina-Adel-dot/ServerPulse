import pytest

from serverpulse.integration import trapz_total


def test_trapezoidal_rule_matches_lecture_example():
    result = trapz_total(
        [0, 1, 2, 3],
        [2.0, 3.0, 4.0, 3.0],
    )

    assert result == pytest.approx(9.5)


def test_server_energy_after_interpolation():
    result = trapz_total(
        [0, 1, 2, 3],
        [2.0, 2.4, 2.75, 3.1],
    )

    assert result == pytest.approx(7.7)


def test_trapezoidal_rule_supports_nonuniform_spacing():
    result = trapz_total(
        [0, 1, 3],
        [2.0, 4.0, 4.0],
    )

    assert result == pytest.approx(11.0)


def test_integration_rejects_missing_values():
    with pytest.raises(ValueError):
        trapz_total(
            [0, 1, 2],
            [2.0, None, 4.0],
        )


def test_integration_rejects_duplicate_timestamps():
    with pytest.raises(ValueError):
        trapz_total(
            [0, 1, 1],
            [2.0, 3.0, 4.0],
        )