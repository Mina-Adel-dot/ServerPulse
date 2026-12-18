# ServerPulse – Portfolio Summary

## Project overview

ServerPulse is an educational Python application that integrates numerical methods into a reproducible server-monitoring analysis workflow. It processes synthetic power and request-queue observations, handles a missing power sample, estimates local queue behavior, computes energy consumption, and evaluates a separate illustrative queue-recovery model.

**Repository:** https://github.com/Mina-Adel-dot/ServerPulse

## CV-ready project entry

**ServerPulse – Integrated Numerical Monitor**  
*Python | Numerical Methods | Pytest | Matplotlib | GitHub Actions*

- Built a modular Python pipeline to validate synthetic server telemetry, estimate a missing power value with linear interpolation, calculate local queue growth using central finite differences, and estimate energy consumption with the composite trapezoidal rule.
- Implemented Euler and fourth-order Runge–Kutta solvers for an independent queue-recovery ODE scenario; compared results with the analytical solution and evaluated step-size convergence.
- Added automated tests, reproducible CSV/JSON outputs, diagnostic figures, and GitHub Actions CI across Python 3.11–3.15. The project has 55 automated tests.

## LinkedIn project description

Developed ServerPulse, an educational numerical-monitoring project that applies core numerical methods to synthetic server power and request-queue samples.

The workflow includes input validation, linear interpolation, central finite differences, trapezoidal energy estimation, Euler and RK4 ODE solvers, and error/convergence analysis. It generates reproducible CSV and JSON reports, visualizations, and an automated test workflow.

All datasets are synthetic. The queue-recovery ODE is a separate illustrative scenario and is not calibrated from the sampled queue measurements.

**Repository:** https://github.com/Mina-Adel-dot/ServerPulse

## LinkedIn post draft

I recently completed ServerPulse, an educational Python project focused on applying numerical methods to a simplified server-monitoring workflow.

The project brings together:
- Linear interpolation for a missing power observation.
- Central finite differences to estimate a local queue growth rate.
- Trapezoidal integration to estimate energy consumption.
- Euler and RK4 methods for a separate queue-recovery scenario.
- Analytical error comparison and step-size refinement.

I also added automated testing, generated reports and plots, and configured GitHub Actions to test the project across Python 3.11–3.15.

The datasets are synthetic and the recovery model is illustrative, so the results are intended for numerical-methods learning rather than production monitoring.

Project repository: https://github.com/Mina-Adel-dot/ServerPulse

#Python #NumericalMethods #SoftwareEngineering #Testing #GitHubActions

## Suggested CV metrics

- 55 automated tests passed locally.
- 5 Python versions covered by GitHub Actions (3.11–3.15).
- 3 generated analytical figures.
- 4 numerical-method families demonstrated: interpolation, differentiation, integration, and ODE solving.

## Academic note

The observed queue samples produce a positive local rate of +9.50 requests/min at minute 5. The ODE recovery simulation is independent and is not fitted to these samples. Keep this distinction clear when presenting or discussing the results.
