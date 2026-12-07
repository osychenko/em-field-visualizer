"""Run and compare independent synthetic detector counting experiments."""
from dataclasses import asdict, replace
import platform
from statistics import median
from time import perf_counter

from simulation.benchmarks.detector import benchmark
from simulation.configuration import DetectorConfig
from simulation.validation import validate_detector


def run_detector(config: DetectorConfig, *, compare=False, repeats=3):
    if type(repeats) is not int or not 1 <= repeats <= 5:
        raise ValueError("repeats must be between 1 and 5")

    def timed(settings, repetitions):
        samples = []
        first = None
        consistent = True
        for _ in range(repetitions):
            start = perf_counter()
            result = benchmark(**asdict(settings))
            samples.append(perf_counter()-start)
            if first is None:
                first = result
            else:
                consistent = consistent and result == first
        return first, samples, consistent

    result, samples, stable = timed(config, repeats if compare else 1)
    validation = validate_detector(result)
    performance = {
        "workers": config.workers,
        "elapsed_seconds": samples,
        "median_seconds": median(samples),
        "repeat_reproducibility": stable,
        "includes_process_startup": True,
    }
    validation["checks"].append({"name": "repeat_reproducibility", "passed": stable,
                                 "observed": stable, "criterion": "identical result"})
    if compare:
        if config.workers == 1:
            serial, baseline, serial_stable = result, samples, stable
        else:
            serial, baseline, serial_stable = timed(replace(config, workers=1), repeats)
        equal = serial == result and serial_stable and stable
        speedup = median(baseline)/median(samples) if median(samples) > 0 else None
        performance.update(serial_elapsed_seconds=baseline, speedup=speedup,
                           worker_count_reproducibility=equal)
        validation["checks"].append({"name": "worker_count_reproducibility", "passed": equal,
                                     "observed": equal, "criterion": "exact result equality"})
    validation["passed"] = all(c["passed"] for c in validation["checks"])
    return {
        "schema_version": 1,
        "experiment_id": "synthetic_poisson_detector",
        "scope": result["scope"],
        "configuration": asdict(config),
        "environment": {"python": platform.python_version(),
                        "numpy": result["numpy_version"], "platform": platform.system()},
        "quantity_units": {"observed_mean": "count/gate", "observed_variance": "count^2/gate^2",
                           "theoretical_standard_error": "count/gate", "fano_factor": "1",
                           "mean_z_score": "1", "elapsed_seconds": "s"},
        "result": result,
        "validation": validation,
        "performance": performance,
    }
