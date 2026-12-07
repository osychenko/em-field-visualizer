"""Reference checks for synthetic Poisson statistics."""
import math

from simulation.benchmarks.detector import CASE_MEANS


def validate_detector(report):
    checks = []

    def check(name, passed, observed, criterion):
        checks.append(dict(name=name, passed=bool(passed), observed=observed,
                           criterion=criterion))

    cases = report["cases"]
    check("reference_cases", [c["expected_counts_per_gate"] for c in cases] == list(CASE_MEANS),
          [c["expected_counts_per_gate"] for c in cases], "exact reference case list")
    n = report["trials_per_case"]
    for case in cases:
        label = str(case["expected_counts_per_gate"])
        check(f"{label}:sample_count", case["gates"] == n, case["gates"], f"equals {n}")
        z = abs(case["mean_z_score"])
        check(f"{label}:mean", math.isfinite(z) and z < 5, z, "absolute z-score < 5")
        fano = case["fano_factor"]
        # Approximate large-sample tolerance, not an exact confidence interval.
        tolerance = max(0.06, 5*math.sqrt(2/(n-1)))
        if n >= 2048:
            check(f"{label}:dispersion", fano is not None and abs(fano-1) <= tolerance,
                  fano, f"absolute deviation from unity <= {tolerance:.6g}")
    return {"passed": all(c["passed"] for c in checks), "checks": checks,
            "dispersion_status": "evaluated" if n >= 2048 else "skipped: fewer than 2048 gates"}
