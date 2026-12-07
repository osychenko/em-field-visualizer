import json
from pathlib import Path
import tempfile
import unittest

from simulation.benchmarks.optics import run_optics, validate, write_optics_html


class OpticsReferenceTests(unittest.TestCase):
    def test_reference_checks(self):
        report = run_optics()
        self.assertTrue(report["validation"]["passed"])
        self.assertEqual(len(report["validation"]["checks"]), 5)
        json.dumps(report, allow_nan=False)

    def test_fixed_cases_and_units(self):
        report = run_optics()
        self.assertEqual(report["configuration"]["wavelengths_nm"], [450, 532, 633])
        self.assertEqual(report["quantity_units"]["energy_ev"], "eV")
        self.assertEqual(report["performance"]["workers"], 1)

    def test_convergence(self):
        rows = run_optics()["result"]["quadrature"]
        self.assertGreater(rows[0]["absolute_error"], rows[-1]["absolute_error"])
        self.assertAlmostEqual(rows[-1]["observed_order"], 2, delta=0.05)

    def test_failure_detection(self):
        result = run_optics()["result"]
        result["photons"][0]["absolute_error_ev"] = 1
        self.assertFalse(validate(result)["passed"])

    def test_html_export(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"optics.html"
            write_optics_html(run_optics()["result"], path)
            self.assertIn("Independent visible-light laboratory references",
                          path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
