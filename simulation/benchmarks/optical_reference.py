"""Fixed published visible-light refractometry comparison, no model fitting."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import platform
from time import perf_counter

import numpy as np

DATA = Path(__file__).with_name("data") / "charms_visible.json"


def run_reference():
    start = perf_counter()
    raw = DATA.read_bytes()
    dataset = json.loads(raw)
    rows = sorted(dataset["rows"], key=lambda r: r["wavelength_nm"])
    if len(rows) != 6 or len({r["wavelength_nm"] for r in rows}) != 6:
        raise ValueError("Expected six distinct published wavelengths")
    w = np.array([r["wavelength_nm"] for r in rows], dtype=float)
    measured = np.array([r["measured_index"] for r in rows], dtype=float)
    reference = np.array([r["published_reference_index"] for r in rows], dtype=float)
    if not (np.all(np.isfinite(w)) and np.all((w >= 543.5) & (w <= 640.1))
            and np.all(np.isfinite(measured)) and np.all(np.isfinite(reference))
            and np.all((measured > 1) & (measured < 2))
            and np.all((reference > 1) & (reference < 2))):
        raise ValueError("Invalid visible refractometry data")
    residual = measured-reference
    # Conservative descriptive comparison scale, not a statistical sigma.
    uncertainty = dataset["uncertainty"]
    scale = uncertainty["measurement_accuracy_upper_estimate"] + uncertainty["interspecimen_variability"]
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Invalid comparison scale")
    metrics = {"bias": float(np.mean(residual)),
               "mae": float(np.mean(np.abs(residual))),
               "rmse": float(np.sqrt(np.mean(residual**2))),
               "max_absolute_residual": float(np.max(np.abs(residual))),
               "mean_absolute_relative_error": float(np.mean(np.abs(residual/reference)))}
    result_rows = [dict(r, residual=float(e), relative_residual=float(e/ref),
                        residual_over_comparison_scale=float(e/scale))
                   for r, e, ref in zip(rows, residual, reference)]
    checks = [
        {"name": "finite_metrics", "passed": all(np.isfinite(v) for v in metrics.values()),
         "observed": metrics, "criterion": "all metrics finite"},
        {"name": "published_pair_count", "passed": len(rows) == 6,
         "observed": len(rows), "criterion": "six distinct rows"},
        {"name": "descriptive_agreement", "passed": bool(np.all(np.abs(residual) <= scale)),
         "observed": metrics["max_absolute_residual"], "criterion": f"absolute residual <= {scale:.8g}"},
    ]
    return {"schema_version": 1, "experiment_id": dataset["dataset_id"],
            "scope": "Published visible-light optical comparison; no fitted or predictive solver.",
            "configuration": {"dataset_sha256": hashlib.sha256(raw).hexdigest(),
                              "dataset_id": dataset["dataset_id"]},
            "environment": {"python": platform.python_version(), "numpy": np.__version__,
                            "platform": platform.system()},
            "source": dataset["source"], "conditions": dataset["conditions"],
            "quantity_units": {"wavelength_nm": "nm", "refractive_index": "1",
                               "residual": "1", "relative_residual": "1"},
            "uncertainty": dict(uncertainty, comparison_scale=scale,
                                comparison_scale_method="sum of two published scales; descriptive only"),
            "result": {"rows": result_rows, "metrics": metrics},
            "validation": {"passed": all(bool(c["passed"]) for c in checks), "checks": checks},
            "performance": {"workers": 1, "elapsed_seconds": perf_counter()-start}}


def write_reference_html(report, path):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    rows = report["result"]["rows"]
    x = [r["wavelength_nm"] for r in rows]
    scale = report["uncertainty"]["comparison_scale"]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Published optical data", "Measured minus reference"))
    for key, name, mode in (("measured_index", "Measured, corrected to 20 C", "markers"),
                             ("published_reference_index", "Published Malitson reference", "lines+markers")):
        fig.add_trace(go.Scatter(x=x, y=[r[key] for r in rows], name=name, mode=mode), row=1, col=1)
    fig.add_trace(go.Scatter(x=x, y=[1e6*r["residual"] for r in rows],
                             name="Residual", mode="markers"), row=1, col=2)
    for y in (-scale*1e6, scale*1e6):
        fig.add_hline(y=y, line_dash="dash", row=1, col=2)
    fig.update_xaxes(title_text="Wavelength (nm)")
    fig.update_yaxes(title_text="Refractive index", row=1, col=1)
    fig.update_yaxes(title_text="Residual (×10⁻⁶)", row=1, col=2)
    fig.update_layout(title="NASA CHARMS Table 4 — published comparison, dashed descriptive bounds")
    fig.write_html(str(path), include_plotlyjs=True, full_html=True)
