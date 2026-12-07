# Phase 14 — Independent scientific experiment framework

The Phase 13 synthetic detector benchmark is now implemented in
`simulation/benchmarks/detector.py`. The previous top-level command and
public functions remain available with the same result schema. The new
entry point wraps this benchmark in a versioned report with configuration,
units, environment, validation, and performance metadata.

## Run

```bash
python -m simulation detector --workers 8 --trials 32768 --compare --repeats 3 --output results/detector-experiment.json --html results/detector-experiment.html
python -m unittest discover -s tests -v
```

The existing NumPy and Plotly requirements are sufficient. The runner exits
with status 1 if numerical validation fails, and 2 for invalid arguments.
JSON is written atomically; the optional HTML uses the legacy Plotly report.

## Report structure

- configuration: validated seed, gates per case and worker count
- environment: Python, NumPy and OS
- quantity_units: explicit counting-statistics units
- result: unchanged Phase 13 payload
- validation: individual reference checks, overall result, and skipped-check status
- performance: wall-clock samples including process startup and median;
  with --compare, serial timings, speedup, and exact result equality

Mean checks use an absolute z-score below five. Dispersion checks use a
heuristic tolerance (at least 0.06) for at least 2048 gates, not a rigorous
hypothesis test; smaller samples skip that check explicitly. These thresholds
are regression criteria, not physical instrument calibration. Repeat equality
is useful only when multiple runs are requested. With --compare, serial
and requested-worker results must agree exactly; runtime is not a pass/fail
criterion. Small jobs may be slower with multiprocessing. Timings are local,
not a cluster-wide scaling claim; each invocation uses one machine.

The CLI supports only the independent synthetic detector benchmark. No new
physical source, transport, geographical impact, or coupled EMP calculations
are introduced. The dashboard is unchanged.
