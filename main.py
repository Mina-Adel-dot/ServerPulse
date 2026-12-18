"""Command-line entry point for ServerPulse."""

from pathlib import Path

from serverpulse.pipeline import run_pipeline


def main() -> None:
    project_root = Path(__file__).resolve().parent

    summary = run_pipeline(project_root)

    print("\n========== SERVERPULSE COMPLETE ==========")

    print(
        "Estimated total energy: "
        f"{summary['power_analysis']['estimated_total_energy_kwh']:.4f} kWh"
    )

    print(
        "Queue rate: "
        f"{summary['queue_analysis']['central_difference_rate']:.4f} "
        "requests/min"
    )

    print(
        "RK4 final queue: "
        f"{summary['ode_model']['rk4_final_queue']:.4f} requests"
    )

    print("\nResults: reports/results/")
    print("Figures: reports/figures/")


if __name__ == "__main__":
    main()