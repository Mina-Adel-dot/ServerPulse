# ServerPulse – Integrated Numerical Monitor

[![Python CI](https://github.com/Mina-Adel-dot/ServerPulse/actions/workflows/tests.yml/badge.svg)](https://github.com/Mina-Adel-dot/ServerPulse/actions/workflows/tests.yml)
![Python versions](https://img.shields.io/badge/Python-3.11--3.15-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-55%20passed-brightgreen)
![Project type](https://img.shields.io/badge/type-Numerical%20Methods-6f42c1)

ServerPulse is an educational Python project demonstrating how numerical methods can support a simplified server-monitoring workflow.

The project applies data validation, linear interpolation, finite differences, trapezoidal integration, ODE solvers, and numerical error analysis.

> **Data notice:** All input measurements are synthetic educational examples. This project does not connect to real servers or production monitoring systems.

## At a glance

| Item | Details |
|---|---|
| Language | Python 3.11+ |
| Numerical methods | Interpolation, differentiation, integration, Euler, RK4 |
| Testing | 55 automated tests |
| CI | GitHub Actions on Python 3.11–3.15 |
| Outputs | CSV, JSON, PNG figures |

## Numerical workflow

1. Validate timestamps, readings, missing observations, and physical ranges.
2. Estimate a missing power measurement using linear interpolation.
3. Estimate the local queue growth rate using a central finite difference.
4. Estimate total energy consumption using the composite trapezoidal rule.
5. Simulate a separate queue-recovery scenario using Euler and RK4.
6. Compare numerical solutions against the analytical solution.
7. Export CSV results, a JSON summary, and plots.

## Main results

| Metric | Result |
|---|---:|
| Interpolated power at hour 2 | 2.75 kW |
| Estimated energy | 7.70 kWh |
| Queue rate at minute 5 | +9.50 requests/min |
| Euler queue after 10 min | 10.7374 requests |
| RK4 queue after 10 min | 13.5340 requests |
| Exact queue after 10 min | 13.5335 requests |

The queue-recovery ODE is an independent illustrative scenario. It is not calibrated from the sampled queue observations. The measured queue data indicates increasing queue size around the sampled interval.

## Visual results

### Server power profile

![Server power profile](reports/figures/power_profile.png)

### Queue recovery scenario

![Illustrative queue recovery scenario](reports/figures/queue_recovery.png)

### Numerical solver error comparison

![Numerical solver error comparison](reports/figures/solver_error_comparison.png)

## Project structure

```text
ServerPulse/
├── data/
│   ├── raw/
│   │   ├── server_power.csv
│   │   └── queue_samples.csv
│   └── processed/
├── docs/
│   ├── technical_report.md
│   ├── decision_memo.md
│   └── portfolio_summary.md
├── reports/
│   ├── figures/
│   └── results/
├── src/
│   └── serverpulse/
├── tests/
├── .github/
│   └── workflows/
│       └── tests.yml
├── main.py
├── pyproject.toml
└── pytest.ini
```

## Requirements

- Python 3.11 or newer
- pip
- Matplotlib for report figures
- pytest for automated tests

## Setup on Windows PowerShell

```powershell
py -3 -m venv .venv

.\\.venv\\Scripts\\python.exe -m pip install --upgrade pip

.\\.venv\\Scripts\\python.exe -m pip install -e ".[dev,reports]"
```

## Run tests

```powershell
.\\.venv\\Scripts\\python.exe -m pytest -v
```

## Run the integrated pipeline

```powershell
.\\.venv\\Scripts\\python.exe .\\main.py
```

## Generated outputs

The pipeline generates:

- `data/processed/server_power_interpolated.csv`
- `reports/results/energy_segments.csv`
- `reports/results/queue_forecast.csv`
- `reports/results/solver_comparison.csv`
- `reports/results/summary.json`
- `reports/figures/power_profile.png`
- `reports/figures/queue_recovery.png`
- `reports/figures/solver_error_comparison.png`

The original raw input files are preserved.

## Numerical methods

- Linear interpolation for a missing observation.
- Central finite differences for the local queue rate.
- Composite trapezoidal integration for energy estimation.
- Euler and fourth-order Runge–Kutta methods for an ODE scenario.
- Analytical reference solutions and step-size refinement for error analysis.

See [the technical report](docs/technical_report.md) for calculations and validation, [the decision memo](docs/decision_memo.md) for interpretation, and [the portfolio summary](docs/portfolio_summary.md) for a concise project description.

## Scope and limitations

ServerPulse is a small educational numerical-methods project. It is not a production monitoring agent, does not collect live telemetry, and does not provide service-level guarantees. The recovery model uses a fixed illustrative decay coefficient and should not be interpreted as an operational forecast.
