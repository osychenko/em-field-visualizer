import json
from pathlib import Path
import tempfile
import unittest

from simulation.benchmarks.optical_uncertainty import run_uncertainty, validate, write_uncertainty_html


class OpticalUncertaintyTests(unittest.TestCase):
    def test_reference(self):
        report = run_uncertainty()
        self.assertTrue(report["validation"]["passed"])
        self.assertEqual(len(report["validation"]["checks"]), 8)
        self.assertAlmostEqual(report["result"]["analytical"]["sd_nm"]**2, 0.05)
        self.assertAlmostEqual(sum(report["result"]["analytical"]["variance_shares"].values()), 1)
        json.dumps(report, allow_nan=False)

    def test_parallel_reproducibility(self):
        report = run_uncertainty(workers=2, compare=True)
        self.assertTrue(report["performance"]["worker_count_reproducibility"])
        self.assertTrue(report["validation"]["passed"])
        self.assertEqual(len(report["validation"]["checks"]), 9)
        self.assertEqual(report["result"], run_uncertainty()["result"])

    def test_invalid_configuration(self):
        for kwargs in ({"seed": -1}, {"workers": 0}, {"workers": 9}, {"workers": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                run_uncertainty(**kwargs)

    def test_failure_detection(self):
        result = run_uncertainty()["result"]
        result["monte_carlo"][-1]["mean_z_score"] = 20
        self.assertFalse(validate(result)["passed"])

    def test_html(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"uncertainty.html"
            write_uncertainty_html(run_uncertainty(), path)
            self.assertIn("Synthetic visible-light spectrometer uncertainty",
                          path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
