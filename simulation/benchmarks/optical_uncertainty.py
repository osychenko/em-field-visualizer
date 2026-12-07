"""Synthetic visible-light spectrometer uncertainty exercise.

The additive errors are hypothetical classroom measurements, not calibrated
instrument uncertainties. No radiation source or transport is represented.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import math
import platform
from time import perf_counter

import numpy as np

NOMINAL_NM = 532.0
READOUT_SD_NM = 0.20
CALIBRATION_SD_NM = 0.10
BLOCK_SIZE = 4096
SAMPLE_SIZES = (8192, 32768, 131072)
GRID_SIZES = (8, 16, 32, 64, 128)


def _sample(task):
    seed, index = task
    rng = np.random.default_rng(np.random.SeedSequence([seed, index]))
    readout = rng.normal(0.0, READOUT_SD_NM, BLOCK_SIZE)
    calibration = rng.normal(0.0, CALIBRATION_SD_NM, BLOCK_SIZE)
    return readout + calibration


def _draw(seed, workers):
    tasks = [(seed, i) for i in range(SAMPLE_SIZES[-1] // BLOCK_SIZE)]
    if workers == 1:
        blocks = list(map(_sample, tasks))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            blocks = list(pool.map(_sample, tasks))
    return np.concatenate(blocks)


def _quadrature():
    # Normal probability within one standard deviation. Simpson's rule on
    # a fixed dimensionless interval; exact value from the error function.
    exact = math.erf(1/math.sqrt(2))
    rows = []
    previous = None
    for n in GRID_SIZES:
        x = np.linspace(-1, 1, n+1)
        y = np.exp(-x*x/2)/math.sqrt(2*math.pi)
        integral = (2/n)/3*(y[0]+y[-1]+4*np.sum(y[1:-1:2])+2*np.sum(y[2:-1:2]))
        error = abs(float(integral)-exact)
        rows.append({"subintervals": n, "probability": float(integral),
                     "reference": exact, "absolute_error": error,
                     "observed_order": math.log2(previous/error) if previous and error else None})
        previous = error
    return rows


def _summarize(errors):
    sd = math.hypot(READOUT_SD_NM, CALIBRATION_SD_NM)
    rows = []
    for n in SAMPLE_SIZES:
        e = errors[:n]
        mean = float(np.mean(e))
        sample_sd = float(np.std(e, ddof=1))
        lo, hi = np.quantile(e, [0.025, 0.975])
        rows.append({"samples": n, "mean_nm": NOMINAL_NM+mean,
                     "mean_error_nm": mean, "sd_nm": sample_sd,
                     "sd_relative_error": abs(sample_sd/sd-1),
                     "mean_z_score": mean/(sd/math.sqrt(n)),
                     "mean_standard_error_nm": sample_sd/math.sqrt(n),
                     "central_95_percent_interval_nm": [NOMINAL_NM+float(lo), NOMINAL_NM+float(hi)],
                     "fraction_within_one_sd": float(np.mean(np.abs(e) <= sd))})
    counts, edges = np.histogram(errors, bins=60, range=(-5*sd, 5*sd))
    return rows, {"error_bin_edges_nm": edges.tolist(), "counts": counts.tolist(),
                  "outside_range": int(errors.size-counts.sum())}


def validate(result, comparison=None):
    rows = result["monte_carlo"]
    quad = result["quadrature"]
    last = rows[-1]
    ref = result["analytical"]
    n = last["samples"]
    checks = []

    def check(name, passed, observed, criterion):
        checks.append({"name": name, "passed": bool(passed), "observed": observed,
                       "criterion": criterion})

    check("sample_counts", [r["samples"] for r in rows] == list(SAMPLE_SIZES),
          [r["samples"] for r in rows], "fixed nested sample sizes")
    check("mean_agreement", abs(last["mean_z_score"]) < 5,
          abs(last["mean_z_score"]), "absolute z-score < 5")
    tolerance = 5/math.sqrt(2*(n-1))
    check("sd_agreement", last["sd_relative_error"] < tolerance,
          last["sd_relative_error"], f"relative error < {tolerance:.8g}")
    p = ref["fraction_within_one_sd"]
    p_error = abs(last["fraction_within_one_sd"]-p)
    check("central_probability", p_error < 5*math.sqrt(p*(1-p)/n),
          p_error, "absolute error below five binomial standard errors")
    interval_error = max(abs(a-b) for a,b in zip(last["central_95_percent_interval_nm"],
                                                  ref["central_95_percent_interval_nm"]))
    check("central_interval", interval_error < 0.015, interval_error,
          "maximum endpoint difference < 0.015 nm (regression tolerance)")
    errs = [r["absolute_error"] for r in quad]
    check("quadrature_convergence", all(b < a for a,b in zip(errs, errs[1:])),
          errs, "strictly decreasing deterministic errors")
    order = quad[-1]["observed_order"]
    check("quadrature_fourth_order", order is not None and 3.9 < order < 4.1,
          order, "final convergence order between 3.9 and 4.1")
    hist = result["histogram"]
    check("histogram_accounting", sum(hist["counts"])+hist["outside_range"] == n,
          sum(hist["counts"])+hist["outside_range"], "accounts for all final samples")
    if comparison is not None:
        check("worker_reproducibility", comparison, comparison, "exact sample array equality")
    return {"passed": all(c["passed"] for c in checks), "checks": checks}


def run_uncertainty(*, seed=2026, workers=1, compare=False):
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("seed must be an unsigned 32-bit integer")
    if type(workers) is not int or not 1 <= workers <= 8:
        raise ValueError("workers must be between 1 and 8")
    start = perf_counter()
    errors = _draw(seed, workers)
    elapsed = perf_counter()-start
    comparison = None
    performance = {"workers": workers, "sampling_seconds": elapsed,
                   "includes_process_startup": True}
    if compare:
        start = perf_counter()
        serial = _draw(seed, 1)
        serial_seconds = perf_counter()-start
        comparison = bool(np.array_equal(errors, serial))
        performance.update(serial_sampling_seconds=serial_seconds,
                           sampling_speedup=serial_seconds/elapsed if elapsed > 0 else None,
                           worker_count_reproducibility=comparison)
    sd = math.hypot(READOUT_SD_NM, CALIBRATION_SD_NM)
    half_width = 1.959963984540054*sd
    rows, hist = _summarize(errors)
    result = {"analytical": {"mean_nm": NOMINAL_NM, "sd_nm": sd,
                             "central_95_percent_interval_nm": [NOMINAL_NM-half_width, NOMINAL_NM+half_width],
                             "fraction_within_one_sd": math.erf(1/math.sqrt(2)),
                             "variance_shares": {"readout": (READOUT_SD_NM/sd)**2,
                                                 "calibration": (CALIBRATION_SD_NM/sd)**2}},
              "monte_carlo": rows, "quadrature": _quadrature(), "histogram": hist}
    return {"schema_version": 1, "experiment_id": "synthetic_visible_spectrometer_uncertainty",
            "scope": "Independent synthetic optical metrology; no physical source or exposure.",
            "configuration": {"nominal_nm": NOMINAL_NM, "readout_sd_nm": READOUT_SD_NM,
                              "calibration_sd_nm": CALIBRATION_SD_NM, "seed": seed,
                              "block_size": BLOCK_SIZE, "sample_sizes": list(SAMPLE_SIZES),
                              "assumptions": "Independent Gaussian errors, calibration redrawn for each hypothetical instrument realization."},
            "environment": {"python": platform.python_version(), "numpy": np.__version__,
                            "platform": platform.system()},
            "quantity_units": {"mean_nm": "nm", "sd_nm": "nm", "error_bin_edges_nm": "nm",
                               "probability": "1", "variance_shares": "1", "sampling_seconds": "s"},
            "result": result, "validation": validate(result, comparison), "performance": performance}


def write_uncertainty_html(report, path):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go

    r = report["result"]
    hist = r["histogram"]
    edges = np.array(hist["error_bin_edges_nm"])
    centers = (edges[:-1]+edges[1:])/2
    widths = np.diff(edges)
    n = r["monte_carlo"][-1]["samples"]
    sd = r["analytical"]["sd_nm"]
    fig = make_subplots(rows=1, cols=3,
                        subplot_titles=("Synthetic wavelength error", "Standard error of mean",
                                        "Simpson quadrature error"))
    fig.add_trace(go.Bar(x=centers, y=np.array(hist["counts"])/(n*widths),
                         width=widths, name="Sample density"), row=1, col=1)
    x = np.linspace(edges[0], edges[-1], 200)
    fig.add_trace(go.Scatter(x=x, y=np.exp(-0.5*(x/sd)**2)/(sd*math.sqrt(2*math.pi)),
                             name="Analytical density"), row=1, col=1)
    mc = r["monte_carlo"]
    sizes = [a["samples"] for a in mc]
    fig.add_trace(go.Scatter(x=sizes, y=[a["mean_standard_error_nm"] for a in mc],
                             name="Estimated standard error", mode="lines+markers"), row=1, col=2)
    fig.add_trace(go.Scatter(x=sizes, y=[sd/math.sqrt(k) for k in sizes],
                             name="Analytical standard error"), row=1, col=2)
    q = r["quadrature"]
    fig.add_trace(go.Scatter(x=[a["subintervals"] for a in q],
                             y=[a["absolute_error"] for a in q],
                             name="Absolute error", mode="lines+markers"), row=1, col=3)
    fig.update_xaxes(title_text="Error (nm)", row=1, col=1)
    fig.update_yaxes(title_text="Probability density (1/nm)", row=1, col=1)
    fig.update_xaxes(title_text="Samples", type="log", row=1, col=2)
    fig.update_yaxes(title_text="Standard error (nm)", type="log", row=1, col=2)
    fig.update_xaxes(title_text="Subintervals", type="log", row=1, col=3)
    fig.update_yaxes(title_text="Absolute error", type="log", row=1, col=3)
    fig.update_layout(title="Synthetic visible-light spectrometer uncertainty")
    fig.write_html(str(path), include_plotlyjs=True, full_html=True)
