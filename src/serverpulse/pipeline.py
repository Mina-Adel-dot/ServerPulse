"""End-to-end ServerPulse numerical analysis pipeline."""

import csv
import json
from pathlib import Path

from serverpulse.data_validation import validate_series
from serverpulse.interpolation import interpolate_missing_at_index
from serverpulse.differentiation import differentiate_at_index
from serverpulse.integration import trapz_total
from serverpulse.ode_solvers import solve_ode, exact_decay
from serverpulse.error_analysis import compare_decay_solvers


def _read_numeric_csv(
    path: Path,
    time_column: str,
    value_column: str,
) -> tuple[list[float], list[float | None]]:
    """Read a two-column numerical dataset."""

    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")

    times = []
    values = []

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError(f"Dataset is empty: {path}")

        missing_headers = {
            time_column,
            value_column,
        } - set(reader.fieldnames)

        if missing_headers:
            raise ValueError(
                f"Missing columns in {path.name}: "
                f"{sorted(missing_headers)}"
            )

        for row_number, row in enumerate(reader, start=2):

            try:
                time = float(row[time_column])

                raw_value = (row[value_column] or "").strip()

                value = (
                    None if raw_value == "" else float(raw_value)
                )

            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Invalid numeric data in {path.name}, "
                    f"row {row_number}."
                ) from exc

            times.append(time)
            values.append(value)

    if not times:
        raise ValueError(f"Dataset contains no records: {path}")

    return times, values


def _write_csv(
    path: Path,
    fieldnames: list[str],
    rows: list[dict],
) -> None:
    """Write a CSV report."""

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(rows)


def _create_plots(
    figures_directory: Path,
    power_times: list[float],
    power_values: list[float],
    power_status: list[str],
    euler_trajectory: list[tuple[float, float]],
    rk4_trajectory: list[tuple[float, float]],
    comparison_records: list,
) -> None:
    """Create project figures using Matplotlib."""

    try:
        import matplotlib
        matplotlib.use("Agg")

        import matplotlib.pyplot as plt

    except ImportError as exc:
        raise RuntimeError(
            "Matplotlib is required for charts. "
            "Install the reports extra."
        ) from exc

    figures_directory.mkdir(parents=True, exist_ok=True)

    # Power profile
    fig, ax = plt.subplots(figsize=(9, 5))

    ax.plot(
        power_times,
        power_values,
        marker="o",
        label="Processed power",
    )

    estimated_indices = [
        i for i, status in enumerate(power_status)
        if status == "interpolated"
    ]

    if estimated_indices:
        ax.scatter(
            [power_times[i] for i in estimated_indices],
            [power_values[i] for i in estimated_indices],
            marker="x",
            s=100,
            label="Interpolated observation",
        )

    ax.set(
        title="Server Power Profile",
        xlabel="Time (hours)",
        ylabel="Power (kW)",
    )

    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(
        figures_directory / "power_profile.png",
        dpi=160,
    )
    plt.close(fig)

    # Queue recovery
    fig, ax = plt.subplots(figsize=(9, 5))

    ax.plot(
        [point[0] for point in euler_trajectory],
        [point[1] for point in euler_trajectory],
        marker="o",
        label="Euler",
    )

    ax.plot(
        [point[0] for point in rk4_trajectory],
        [point[1] for point in rk4_trajectory],
        marker="s",
        label="RK4",
    )

    ax.set(
        title="Illustrative Queue Recovery Scenario",
        xlabel="Time (minutes)",
        ylabel="Simulated queue (requests)",
    )

    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(
        figures_directory / "queue_recovery.png",
        dpi=160,
    )
    plt.close(fig)

    # Error comparison
    fig, ax = plt.subplots(figsize=(9, 5))

    for method in ("euler", "rk4"):

        method_records = [
            record for record in comparison_records
            if record.method == method
        ]

        ordered = sorted(
            method_records,
            key=lambda record: record.step_size,
        )

        ax.plot(
            [record.step_size for record in ordered],
            [record.absolute_error for record in ordered],
            marker="o",
            label=method.upper(),
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.invert_xaxis()

    ax.set(
        title="Numerical Solver Error Comparison",
        xlabel="Step size (minutes)",
        ylabel="Absolute error (requests)",
    )

    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(
        figures_directory / "solver_error_comparison.png",
        dpi=160,
    )
    plt.close(fig)


def run_pipeline(
    project_root: str | Path,
    *,
    create_plots: bool = True,
) -> dict:
    """Execute all numerical analysis stages."""

    root = Path(project_root).resolve()

    raw_directory = root / "data" / "raw"
    processed_directory = root / "data" / "processed"

    results_directory = root / "reports" / "results"
    figures_directory = root / "reports" / "figures"

    # --------------------------------------
    # 1. Read datasets
    # --------------------------------------

    power_times, raw_power = _read_numeric_csv(
        raw_directory / "server_power.csv",
        "time_h",
        "power_kw",
    )

    queue_times, queue_values = _read_numeric_csv(
        raw_directory / "queue_samples.csv",
        "time_min",
        "queue_requests",
    )

    # --------------------------------------
    # 2. Validate datasets
    # --------------------------------------

    power_report = validate_series(
        power_times,
        raw_power,
        allow_missing=True,
        min_value=0,
    )

    queue_report = validate_series(
        queue_times,
        queue_values,
        allow_missing=False,
        min_value=0,
    )

    if len(queue_times) < 3:
        raise ValueError(
            "At least three queue observations are required "
            "for central differentiation."
        )

    # --------------------------------------
    # 3. Interpolate missing power readings
    # --------------------------------------

    processed_power = list(raw_power)

    power_status = [
        "observed" if value is not None else "missing"
        for value in raw_power
    ]

    interpolation_records = []

    for index in power_report.missing_indices:

        result = interpolate_missing_at_index(
            power_times,
            raw_power,
            index,
        )

        processed_power[index] = result.estimated_value
        power_status[index] = "interpolated"

        interpolation_records.append({
            "index": result.index,
            "time_h": result.time,
            "estimated_power_kw": result.estimated_value,
            "method": result.method,
        })

    if any(value is None for value in processed_power):
        raise ValueError(
            "Some power observations could not be interpolated."
        )

    numeric_power = [
        float(value) for value in processed_power
    ]

    # --------------------------------------
    # 4. Save processed power dataset
    # --------------------------------------

    processed_power_rows = []

    for time, power, status in zip(
        power_times,
        numeric_power,
        power_status,
    ):

        processed_power_rows.append({
            "time_h": time,
            "power_kw": power,
            "measurement_status": status,
        })

    _write_csv(
        processed_directory / "server_power_interpolated.csv",
        [
            "time_h",
            "power_kw",
            "measurement_status",
        ],
        processed_power_rows,
    )

    # --------------------------------------
    # 5. Numerical differentiation
    # --------------------------------------

    target_index = len(queue_times) // 2

    queue_rate = differentiate_at_index(
        queue_times,
        queue_values,
        target_index,
        method="central",
    )

    # --------------------------------------
    # 6. Numerical integration
    # --------------------------------------

    total_energy = trapz_total(
        power_times,
        numeric_power,
    )

    energy_rows = []

    for index in range(len(power_times) - 1):

        width = (
            power_times[index + 1] - power_times[index]
        )

        segment_energy = (
            (numeric_power[index] + numeric_power[index + 1])
            / 2.0
        ) * width

        energy_rows.append({
            "start_time_h": power_times[index],
            "end_time_h": power_times[index + 1],
            "power_start_kw": numeric_power[index],
            "power_end_kw": numeric_power[index + 1],
            "energy_kwh": segment_energy,
        })

    _write_csv(
        results_directory / "energy_segments.csv",
        [
            "start_time_h",
            "end_time_h",
            "power_start_kw",
            "power_end_kw",
            "energy_kwh",
        ],
        energy_rows,
    )

    # --------------------------------------
    # 7. ODE simulation
    # --------------------------------------

    initial_queue = 100.0
    decay_rate = 0.2
    forecast_duration = 10.0
    ode_step_size = 1.0

    def queue_decay(t: float, q: float) -> float:
        return -decay_rate * q

    euler_trajectory = solve_ode(
        queue_decay,
        0.0,
        initial_queue,
        forecast_duration,
        ode_step_size,
        method="euler",
    )

    rk4_trajectory = solve_ode(
        queue_decay,
        0.0,
        initial_queue,
        forecast_duration,
        ode_step_size,
        method="rk4",
    )

    forecast_rows = []

    for euler_point, rk4_point in zip(
        euler_trajectory,
        rk4_trajectory,
    ):

        time = rk4_point[0]

        forecast_rows.append({
            "time_min": time,
            "euler_queue": euler_point[1],
            "rk4_queue": rk4_point[1],
            "exact_queue": exact_decay(
                time,
                initial_queue,
                decay_rate,
            ),
        })

    _write_csv(
        results_directory / "queue_forecast.csv",
        [
            "time_min",
            "euler_queue",
            "rk4_queue",
            "exact_queue",
        ],
        forecast_rows,
    )

    # --------------------------------------
    # 8. Error analysis
    # --------------------------------------

    step_sizes = [1.0, 0.5, 0.25, 0.1]

    comparison_records = compare_decay_solvers(
        step_sizes,
        initial_value=initial_queue,
        decay_rate=decay_rate,
        duration=1.0,
    )

    comparison_rows = [
        {
            "method": record.method,
            "step_size": record.step_size,
            "steps": record.steps,
            "approximation": record.approximation,
            "exact_value": record.exact_value,
            "absolute_error": record.absolute_error,
            "relative_error_percent": (
                record.relative_error_percent
            ),
        }
        for record in comparison_records
    ]

    _write_csv(
        results_directory / "solver_comparison.csv",
        [
            "method",
            "step_size",
            "steps",
            "approximation",
            "exact_value",
            "absolute_error",
            "relative_error_percent",
        ],
        comparison_rows,
    )

    # --------------------------------------
    # 9. Build summary
    # --------------------------------------

    summary = {
        "project": "ServerPulse",
        "data_type": "Synthetic educational data",
        "power_analysis": {
            "time_unit": "hours",
            "power_unit": "kW",
            "energy_unit": "kWh",
            "record_count": power_report.record_count,
            "equally_spaced": power_report.equally_spaced,
            "missing_indices": list(
                power_report.missing_indices
            ),
            "interpolations": interpolation_records,
            "estimated_total_energy_kwh": total_energy,
        },
        "queue_analysis": {
            "time_unit": "minutes",
            "queue_unit": "requests",
            "record_count": queue_report.record_count,
            "equally_spaced": queue_report.equally_spaced,
            "central_difference_time_min": queue_times[target_index],
            "central_difference_rate": queue_rate,
            "rate_unit": "requests/min",
        },
        "ode_model": {
            "equation": "dQ/dt = -kQ",
            "scenario_type": "Independent illustrative recovery scenario",
            "calibrated_from_queue_samples": False,
            "relationship_to_observed_queue": (
                "Not fitted to sampled queue observations."
            ),
            "initial_condition": initial_queue,
            "decay_rate_per_minute": decay_rate,
            "forecast_duration_minutes": forecast_duration,
            "step_size_minutes": ode_step_size,
            "euler_final_queue": euler_trajectory[-1][1],
            "rk4_final_queue": rk4_trajectory[-1][1],
            "exact_final_queue": exact_decay(
                forecast_duration,
                initial_queue,
                decay_rate,
            ),
        },
        "assumptions": [
            "Power changes approximately linearly between "
            "neighboring observations used for interpolation.",
            "The ODE is an independent illustrative recovery scenario and is not inferred from sampled queue observations.",
            "The queue model assumes a fixed decay parameter.",
            "Power and queue datasets have separate time scales.",
            "All input measurements are synthetic.",
        ],
        "limitations": [
            "Interpolated readings are estimates, not measurements.",
            "The ODE decay parameter is illustrative and is not estimated from sampled queue data.",
            "Forecast results are conditional on the model assumptions.",
        ],
    }

    results_directory.mkdir(parents=True, exist_ok=True)

    with (
        results_directory / "summary.json"
    ).open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # --------------------------------------
    # 10. Create figures
    # --------------------------------------

    if create_plots:
        _create_plots(
            figures_directory,
            power_times,
            numeric_power,
            power_status,
            euler_trajectory,
            rk4_trajectory,
            comparison_records,
        )

    return summary