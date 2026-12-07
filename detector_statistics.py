"""Standalone synthetic detector-counting benchmark (not a radiation transport model)."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path

import numpy as np

CASE_MEANS = (1, 4, 16, 64)  # arbitrary expected counts per independent gate
BLOCK_SIZE = 2048


def _sample_block(task):
    seed, case_index, block_index, size = task
    rng = np.random.default_rng(np.random.SeedSequence([seed, case_index, block_index]))
    counts = rng.poisson(CASE_MEANS[case_index], size=size)
    return case_index, size, int(counts.sum()), int(np.dot(counts, counts))


def benchmark(*, trials=32768, seed=2026, workers=1):
    """Sample independent idealized Poisson gates; return aggregate moments."""
    if not isinstance(trials, int) or not 2 <= trials <= 1_000_000:
        raise ValueError("trials must be an integer between 2 and 1000000")
    if not isinstance(seed, int) or not 0 <= seed < 2**32:
        raise ValueError("seed must be an unsigned 32-bit integer")
    if not isinstance(workers, int) or not 1 <= workers <= 8:
        raise ValueError("workers must be an integer between 1 and 8")

    tasks = [
        (seed, i, start // BLOCK_SIZE, min(BLOCK_SIZE, trials - start))
        for i in range(len(CASE_MEANS))
        for start in range(0, trials, BLOCK_SIZE)
    ]
    if workers == 1:
        results = list(map(_sample_block, tasks))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_sample_block, tasks, chunksize=4))

    totals = [[0, 0, 0] for _ in CASE_MEANS]
    for i, n, s, q in results:
        totals[i][0] += n
        totals[i][1] += s
        totals[i][2] += q

    cases = []
    for expected, (n, s, q) in zip(CASE_MEANS, totals):
        mean = s / n
        variance = (n * q - s * s) / (n * (n - 1))
        sem = math.sqrt(expected / n)
        cases.append({
            "expected_counts_per_gate": expected,
            "gates": n,
            "observed_mean": mean,
            "observed_variance": variance,
            "theoretical_standard_error": sem,
            "mean_z_score": (mean - expected) / sem,
            "fano_factor": variance / mean if mean else None,
        })

    return {
        "schema_version": 1,
        "experiment": "synthetic_poisson_detector",
        "units": "counts per independent synthetic gate",
        "scope": "Idealized independent counting statistics; no physical source or exposure.",
        "seed": seed,
        "trials_per_case": trials,
        "block_size": BLOCK_SIZE,
        "numpy_version": np.__version__,
        "cases": cases,
    }


def write_html(report, path):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go

    cases = report["cases"]
    x = [c["expected_counts_per_gate"] for c in cases]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Mean count", "Fano factor"))
    fig.add_trace(go.Scatter(x=x, y=x, name="Poisson expectation", mode="lines"), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=x, y=[c["observed_mean"] for c in cases], mode="markers",
        name="Sample mean", error_y=dict(
            type="data", array=[1.96*c["theoretical_standard_error"] for c in cases],
            visible=True),
    ), row=1, col=1)
    fig.add_trace(go.Scatter(x=x, y=[1]*len(x), mode="lines", name="Ideal Fano factor"), row=1, col=2)
    fig.add_trace(go.Scatter(x=x, y=[c["fano_factor"] for c in cases],
                             mode="markers", name="Sample Fano factor"), row=1, col=2)
    fig.update_xaxes(title_text="Expected synthetic counts per gate")
    fig.update_yaxes(title_text="Counts per gate", row=1, col=1)
    fig.update_yaxes(title_text="Variance / mean", row=1, col=2)
    fig.update_layout(title="Independent synthetic detector benchmark (mean: ±1.96 theoretical SE)")
    fig.write_html(str(path), include_plotlyjs=True, full_html=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=32768)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", type=Path, default=Path("detector-benchmark.json"))
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    if args.html and args.html.resolve() == args.output.resolve():
        parser.error("--html and --output must be different files")
    try:
        report = benchmark(trials=args.trials, seed=args.seed, workers=args.workers)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        write_html(report, args.html)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
