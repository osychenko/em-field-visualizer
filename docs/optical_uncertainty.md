# Phase 17 — Synthetic visible-light spectrometer uncertainty

A fixed synthetic 532 nm optical measurement with two independent additive
Gaussian errors, hypothetical standard deviations 0.20 nm (readout) and
0.10 nm (calibration). These are invented classroom inputs, not uncertainties
from NASA CHARMS or any real instrument. The calibration error is redrawn for
each independent hypothetical instrument realization; it is not the common
systematic offset of repeated readings on one instrument.

```bash
python -m simulation optical-uncertainty --workers 8 --compare --output results/optical-uncertainty.json --html results/optical-uncertainty.html
python -m unittest discover -s tests -p test_optical_uncertainty.py -v
```

The exact output standard deviation is sqrt(0.20²+0.10²) nm. The
analytical variance shares are 80% and 20%. The central 95% interval
describes the distribution of individual synthetic realizations, not a
confidence interval for the mean. Monte Carlo summaries use nested prefixes
of 8192, 32768 and 131072 samples. Random streams are assigned by fixed block
index; worker count does not affect their ordering. With --compare, exact
sample-array equality is checked against serial execution in the same NumPy
environment. The timings cover sampling including process startup, not the
whole report; small jobs may be slower in parallel.

An independent deterministic exercise integrates the standard normal density
on [-1,1] with composite Simpson quadrature, checking fourth-order convergence
against the error function. Unlike deterministic integration errors, realized
Monte Carlo estimation errors need not decrease monotonically. Regression
thresholds are generous diagnostics, not formal simultaneous significance
tests. The HTML plots a histogram against the analytical density, sample-mean
standard error and quadrature error. No new dependencies or dashboard changes.

This example does not model radiation transport, charged-particle production,
physical electromagnetic fields or geographical impact.
