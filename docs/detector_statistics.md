# Phase 13 — Independent detector counting statistics

This standalone numerical laboratory introduces reproducible Monte Carlo
aggregation, uncertainty estimates, worker-count-independent random streams,
and versioned JSON output. It does not modify the existing dashboard or
connect the detector to the globe, particle scenes, or electromagnetic models.

## Run

From the repository root, with the existing Python requirements installed:

```bash
python detector_statistics.py --workers 8 --trials 32768 \
  --output /tmp/detector-benchmark.json \
  --html /tmp/detector-benchmark.html
python -m unittest discover -s tests -p test_detector_statistics.py -v
```

Open the HTML file locally. If using VS Code Remote SSH, download the HTML
file to your local machine first. Plotly is embedded, so no external assets
or server are needed. No new dependencies are introduced.

## Statistical model

Four fixed artificial Poisson means (1, 4, 16, 64 counts per gate) provide
reference cases. The theoretical mean and variance equal the Poisson mean;
the theoretical standard error of the sample mean is sqrt(mean / gates).
The Fano factor (sample variance / sample mean) tends to one.
The displayed error bars are a normal approximation using the theoretical
standard error, not measurement confidence bounds for a physical instrument.

The seeded random streams are assigned to fixed blocks independently of
worker count. Only integer counts and sums of squares are aggregated.
The JSON records the seed, NumPy version, case parameters, and statistics.
Reproducibility is expected within the same NumPy environment.

The default run is deliberately small. Multiprocessing overhead can exceed
the benefit for small examples; use one worker for routine runs. The
eight-worker option demonstrates scheduling, not a speedup guarantee.

This is a synthetic statistical benchmark, not a calibrated detector,
photon transport solver, physical source model, or EMP prediction.
It does not specify radiation intensity, geometry, altitude, or exposure.
