# Phase 18 — Scientific experiment reports

A fourth dashboard mode displays precomputed reports from Phases 14–17.
It does not run numerical experiments from the browser or connect them to
the globe or other scenes.

Generate any of these reports from the repository root:

```bash
python -m simulation detector --output results/detector-experiment.json
python -m simulation optics --output results/optics-reference.json
python -m simulation optical-reference --output results/optical-reference.json
python -m simulation optical-uncertainty --output results/optical-uncertainty.json
python app.py --port 8050
```

Open the dashboard, choose Scientific experiments, select a report and
click Load local report. Alternatively upload a supported JSON file of up
to 256 KiB from your browser. The loaded report stays in memory in the
current browser tab until another report is loaded or the page is reloaded.
There is no upload persistence on disk. Download loaded JSON exports the
loaded object, not the original byte representation.

Charts use fixed experiment-specific numeric fields, and metadata and
recorded validation criteria are displayed as text. No arbitrary chart
specification, uploaded HTML, path selection or simulation execution is
supported. Uploaded reports are checked for structure and numeric plot
inputs, not scientifically authenticated. PASS/FAIL is the status recorded
by the CLI, not a fresh validation run. Legacy unwrapped Phase 13 JSON,
the infrastructure diagnostics report and unknown report types are not
supported. The detector wrapper from Phase 14 is supported.

This is a read-only viewer for independent synthetic detector and visible
optics experiments. It contains no predictive nuclear radiation, atmospheric
transport, electromagnetic coupling or geographical effects calculation.

Run tests with `python -m unittest discover -s tests -v`.
