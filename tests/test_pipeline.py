import csv
import json

import pytest

from serverpulse.pipeline import run_pipeline


def create_project(tmp_path, power_csv=None, queue_csv=None):
    raw = tmp_path / "data" / "raw"
    raw.mkdir(parents=True)

    if power_csv is None:
        power_csv = (
            "time_h,power_kw\n"
            "0,2.0\n"
            "1,2.4\n"
            "2,\n"
            "3,3.1\n"
        )

    if queue_csv is None:
        queue_csv = (
            "time_min,queue_requests\n"
            "4,42\n"
            "5,50\n"
            "6,61\n"
        )

    (raw / "server_power.csv").write_text(
        power_csv,
        encoding="utf-8",
    )

    (raw / "queue_samples.csv").write_text(
        queue_csv,
        encoding="utf-8",
    )


def test_pipeline_computes_expected_results(tmp_path):
    create_project(tmp_path)

    summary = run_pipeline(
        tmp_path,
        create_plots=False,
    )

    assert summary["power_analysis"][
        "estimated_total_energy_kwh"
    ] == pytest.approx(7.7)

    assert summary["queue_analysis"][
        "central_difference_rate"
    ] == pytest.approx(9.5)

    exact = summary["ode_model"]["exact_final_queue"]
    euler = summary["ode_model"]["euler_final_queue"]
    rk4 = summary["ode_model"]["rk4_final_queue"]

    assert abs(exact - rk4) < abs(exact - euler)


def test_pipeline_preserves_raw_power_and_marks_estimate(tmp_path):
    create_project(tmp_path)

    raw_path = tmp_path / "data" / "raw" / "server_power.csv"
    original_raw = raw_path.read_text(encoding="utf-8")

    run_pipeline(tmp_path, create_plots=False)

    assert raw_path.read_text(encoding="utf-8") == original_raw

    output_path = (
        tmp_path
        / "data"
        / "processed"
        / "server_power_interpolated.csv"
    )

    with output_path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    assert rows[2]["measurement_status"] == "interpolated"
    assert float(rows[2]["power_kw"]) == pytest.approx(2.75)


def test_pipeline_writes_required_reports(tmp_path):
    create_project(tmp_path)

    run_pipeline(tmp_path, create_plots=False)

    results = tmp_path / "reports" / "results"

    expected_files = [
        "energy_segments.csv",
        "queue_forecast.csv",
        "solver_comparison.csv",
        "summary.json",
    ]

    for filename in expected_files:
        assert (results / filename).is_file()


def test_pipeline_rejects_consecutive_missing_power_values(tmp_path):
    create_project(
        tmp_path,
        power_csv=(
            "time_h,power_kw\n"
            "0,2.0\n"
            "1,\n"
            "2,\n"
            "3,3.1\n"
        ),
    )

    with pytest.raises(ValueError):
        run_pipeline(tmp_path, create_plots=False)


def test_pipeline_rejects_missing_queue_observations(tmp_path):
    create_project(
        tmp_path,
        queue_csv=(
            "time_min,queue_requests\n"
            "4,42\n"
            "5,\n"
            "6,61\n"
        ),
    )

    with pytest.raises(ValueError):
        run_pipeline(tmp_path, create_plots=False)


def test_summary_declares_synthetic_data_and_assumptions(tmp_path):
    create_project(tmp_path)

    run_pipeline(tmp_path, create_plots=False)

    summary_path = (
        tmp_path / "reports" / "results" / "summary.json"
    )

    summary = json.loads(
        summary_path.read_text(encoding="utf-8")
    )

    assert summary["data_type"] == "Synthetic educational data"
    assert len(summary["assumptions"]) > 0
    assert len(summary["limitations"]) > 0

def test_ode_model_is_explicitly_independent_of_observed_queue(tmp_path):
    create_project(tmp_path)

    summary = run_pipeline(
        tmp_path,
        create_plots=False,
    )

    ode = summary["ode_model"]

    assert ode["calibrated_from_queue_samples"] is False
    assert "independent" in ode["scenario_type"].lower()
    assert "not fitted" in ode["relationship_to_observed_queue"].lower()

    assert summary["queue_analysis"][
        "central_difference_rate"
    ] == pytest.approx(9.5)
