import json
from pathlib import Path
import tempfile
import unittest

from simulation.benchmarks.optical_reference import run_reference, write_reference_html


class OpticalReferenceTests(unittest.TestCase):
    def test_published_rows_and_metrics(self):
        report = run_reference()
        rows = report["result"]["rows"]
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0]["wavelength_nm"], 543.5)
        self.assertEqual(rows[-1]["measured_index"], 1.456820)
        self.assertAlmostEqual(report["result"]["metrics"]["bias"], 0.5e-6, places=12)
        self.assertAlmostEqual(report["result"]["metrics"]["max_absolute_residual"], 11e-6, places=12)
        self.assertTrue(report["validation"]["passed"])
        json.dumps(report, allow_nan=False)

    def test_metadata(self):
        report = run_reference()
        self.assertEqual(report["conditions"]["corrected_temperature_c"], 20)
        self.assertEqual(len(report["configuration"]["dataset_sha256"]), 64)
        self.assertAlmostEqual(report["uncertainty"]["comparison_scale"], 3e-5)
        self.assertIn("descriptive only", report["uncertainty"]["comparison_scale_method"])

    def test_html(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"comparison.html"
            write_reference_html(run_reference(), path)
            self.assertIn("NASA CHARMS Table 4", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
