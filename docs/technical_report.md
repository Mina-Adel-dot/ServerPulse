# ServerPulse – Numerical Methods Technical Report

## 1. Objective

This project demonstrates an integrated numerical workflow for simplified server-power and request-queue observations.

The datasets are synthetic and are used only for educational numerical analysis.

## 2. Input data and validation

### 2.1 Power measurements

| Time (h) | Power (kW) | Status |
|---:|---:|---|
| 0 | 2.00 | Observed |
| 1 | 2.40 | Observed |
| 2 | Missing | Missing |
| 3 | 3.10 | Observed |

The original CSV is retained. The missing observation is estimated in a separate processed dataset.

### 2.2 Queue measurements

| Time (min) | Queue (requests) |
|---:|---:|
| 4 | 42 |
| 5 | 50 |
| 6 | 61 |

The validation stage checks timestamp ordering, duplicate timestamps, input lengths, finite values, missing observations, and configured value constraints.

## 3. Linear interpolation

The missing power value at hour 2 is estimated using the observations at hours 1 and 3.

The linear interpolation formula is:

P(t) = P(t0) + [(t - t0) / (t1 - t0)] × [P(t1) - P(t0)]

Substitution:

P(2) = 2.4 + [(2 - 1) / (3 - 1)] × (3.1 - 2.4)

P(2) = 2.4 + 0.5 × 0.7

**P(2) = 2.75 kW**

This is an estimate, not a recovered measurement.

## 4. Numerical integration

Total energy is estimated using the composite trapezoidal rule:

E ≈ Σ [(P(i) + P(i+1)) / 2] × Δt

The sampling interval is one hour.

First interval:

E1 = [(2.00 + 2.40) / 2] × 1 = 2.20 kWh

Second interval:

E2 = [(2.40 + 2.75) / 2] × 1 = 2.575 kWh

Third interval:

E3 = [(2.75 + 3.10) / 2] × 1 = 2.925 kWh

Total:

E = 2.20 + 2.575 + 2.925

**E = 7.70 kWh**

The estimate depends on the interpolated power value and the trapezoidal approximation between samples.

## 5. Numerical differentiation

The local queue growth rate at minute 5 is estimated using a central finite difference.

For equally spaced observations:

Q'(t_i) ≈ [Q(i+1) - Q(i-1)] / (2h)

Here, h = 1 minute.

Q'(5) ≈ (61 - 42) / (6 - 4)

**Q'(5) = 9.50 requests/min**

The positive result indicates that the sampled queue was increasing around minute 5.

This is a local rate estimate; it does not establish a long-term trend.

## 6. Independent ODE recovery scenario

The project also demonstrates how a queue might behave under a hypothetical proportional-decay recovery assumption.

The model is:

dQ/dt = -kQ

Q(0) = 100

k = 0.2 per minute

The analytical solution is:

Q(t) = 100 × exp(-0.2t)

At t = 10 minutes:

**Q(10) = 13.53352832 requests**

The numerical solvers are evaluated against this analytical reference.

| Method | Queue after 10 min | Absolute error |
|---|---:|---:|
| Euler, h = 1 min | 10.73741824 | 2.79611008 |
| RK4, h = 1 min | 13.53395484 | 0.00042652 |
| Analytical solution | 13.53352832 | 0 |

RK4 is substantially more accurate for this scenario and step size.

### Important interpretation

This ODE scenario is independent of the measured queue sample. The measured sample indicates a positive queue growth rate, while the ODE assumes a recovery regime with proportional queue decay.

The decay coefficient is illustrative and is not estimated from the three queue observations. Therefore, the ODE output must not be presented as a forecast calibrated from those measurements.

## 7. Step-size refinement and error analysis

For the one-minute analytical comparison interval, the implementation evaluates smaller numerical step sizes.

### Euler method

| Step size (min) | Absolute error |
|---:|---:|
| 1.00 | 1.8730753078 |
| 0.50 | 0.8730753078 |
| 0.25 | 0.4224503078 |
| 0.10 | 0.1657946190 |

### Fourth-order Runge–Kutta (RK4)

| Step size (min) | Absolute error |
|---:|---:|
| 1.00 | 0.0002580255 |
| 0.50 | 0.0000148328 |
| 0.25 | 0.0000008892 |
| 0.10 | 0.0000000222 |

Reducing the step size improves the accuracy of both methods for this decay problem. RK4 converges much more rapidly in this example.

## 8. Validation

The automated test suite covers:

- Data validation and invalid input handling.
- Linear interpolation and boundary conditions.
- Forward, backward, and central differences.
- Trapezoidal integration.
- Euler and RK4 ODE steps and trajectories.
- Analytical reference values and error calculations.
- Integrated pipeline outputs and preservation of raw data.

The local verification run completed with **55 passing tests**.

The pipeline also generated the processed CSV, result CSV files, JSON summary, and three figures.

## 9. Assumptions and limitations

1. All input values are synthetic educational data.
2. Linear interpolation assumes a straight-line change between neighboring observations.
3. The trapezoidal rule approximates the power curve between sample times.
4. The queue derivative is a local estimate from three observations.
5. The ODE uses a fixed proportional-decay coefficient.
6. The ODE scenario is separate from the sampled queue history.
7. No uncertainty intervals or production telemetry are included.

## 10. Conclusion

The integrated workflow demonstrates how interpolation, numerical differentiation, numerical integration, ODE solvers, and error analysis can be combined in a reproducible Python application.

The power series produces an estimated energy total of 7.70 kWh. The sampled queue series has a local positive growth rate of 9.50 requests per minute. The independent decay scenario shows that RK4 is substantially more accurate than Euler at the selected step size.

These results demonstrate numerical methods and their limitations; they are not operational measurements or production forecasts.