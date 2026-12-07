import json
from pathlib import Path
import tempfile
import unittest

from detector_statistics import benchmark
from simulation.configuration import DetectorConfig
from simulation.experiment import run_detector
from simulation.results import write_json
from simulation.validation import validate_detector


class ExperimentFrameworkTests(unittest.TestCase):
    def test_reference_and_compatibility(self):
        config = DetectorConfig()
        report = run_detector(config)
        self.assertTrue(report["validation"]["passed"])
        self.assertEqual(report["result"], benchmark())
        self.assertEqual(report["quantity_units"]["fano_factor"], "1")

    def test_parallel_comparison(self):
        report = run_detector(DetectorConfig(trials=5000, workers=2), compare=True, repeats=2)
        self.assertTrue(report["performance"]["worker_count_reproducibility"])
        self.assertTrue(report["validation"]["passed"])
        self.assertEqual(len(report["performance"]["elapsed_seconds"]), 2)
        self.assertGreater(report["performance"]["speedup"], 0)

    def test_failure_detection(self):
        result = benchmark()
        result["cases"][0]["mean_z_score"] = 20
        self.assertFalse(validate_detector(result)["passed"])

    def test_small_sample(self):
        report = run_detector(DetectorConfig(trials=10))
        self.assertIn("skipped", report["validation"]["dispersion_status"])

    def test_config(self):
        for kwargs in ({"workers": 9}, {"trials": 1}, {"seed": -1}, {"workers": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                DetectorConfig(**kwargs)

    def test_json_roundtrip_and_nonfinite_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "report.json"
            report = run_detector(DetectorConfig())
            write_json(path, report)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), report)
            with self.assertRaises(ValueError):
                write_json(path, {"bad": float("nan")})
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), report)


if __name__ == "__main__":
    unittest.main()
