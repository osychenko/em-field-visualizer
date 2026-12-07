# Phase 19 — Fixed numerical optical cavity

A single standing visible-light mode at 532 nm in a perfectly reflecting
ideal cavity of length 1064 nm. The four half-wave lobes have fixed nodes
at the mirrors. The spatial dependence is analytical; velocity Verlet
integrates the time coefficient of the known mode, with normalized initial
amplitude one and zero initial derivative. The independent variable for
integration is dimensionless optical phase; display time is converted to
femtoseconds. The modal energy diagnostic is dimensionless, not joules.

This is actual numerical temporal integration of a single optical mode,
not an arbitrary Maxwell solver. No source, arbitrary materials, radiation
transport, external fields, pulse propagation, reflection/transmission
solver, coupling or geographic effects are implemented.

## Run

```bash
python -m simulation optical-cavity --output results/optical-cavity.json --html results/optical-cavity.html
python -m unittest discover -s tests -p test_optical_cavity.py -v
python app.py --port 8050
```

Choose Physics laboratory, then Numerical optical cavity. The scene
shows the normalized field shape along the cavity and the integrated time
coefficient alongside the exact cosine reference. Play/pause or scrub
65 frames covering four optical cycles. The CLI report contains 1025 fine
time samples, convergence at four resolutions and six numerical checks.
The report has its own HTML viewer and is not included in the Phase 18
JSON upload registry.

The expected second-order temporal convergence is checked by comparing
32, 64, 128 and 256 steps per cycle. The final normalized amplitude error
should be below 0.001, and maximum relative modal energy error below 0.0003.
These checks validate this particular reduced optical oscillator only.
No new dependencies. The single process is adequate for the tiny fixed
workload. The existing dashboard scenes and report types are unchanged.
