import json
from pathlib import Path
import tempfile
import unittest

from simulation.benchmarks.optical_cavity import run_cavity, cavity_figure, write_cavity_html


class OpticalCavityTests(unittest.TestCase):
    def test_numeric_reference(self):
        report = run_cavity()
        self.assertTrue(report["validation"]["passed"])
        self.assertEqual(len(report["validation"]["checks"]), 6)
        self.assertAlmostEqual(report["configuration"]["optical_period_fs"], 1.77456, places=5)
        rows = report["result"]["convergence"]
        self.assertAlmostEqual(rows[-1]["observed_order"], 2, delta=.05)
        self.assertLess(rows[-1]["maximum_amplitude_error"], .001)
        json.dumps(report, allow_nan=False)

    def test_series_and_reproducibility(self):
        result = run_cavity()["result"]
        self.assertEqual(result, run_cavity()["result"])
        series = result["series"]
        self.assertEqual(len(series["time_fs"]), 1025)
        self.assertEqual(series["numerical"][0], 1)
        self.assertAlmostEqual(series["analytical"][-1], 1)
        self.assertEqual(series["time_fs"][0], 0)

    def test_animation(self):
        fig = cavity_figure()
        self.assertEqual(len(fig.frames), 65)
        self.assertEqual(len(fig.data), 5)
        self.assertEqual(fig.frames[-1].name, "1024")
        self.assertAlmostEqual(float(fig.frames[1].data[0].y[0]), 0)

    def test_html(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"cavity.html"
            write_cavity_html(run_cavity(), path)
            html = path.read_text(encoding="utf-8")
            self.assertIn("Plotly.addFrames", html)
            self.assertIn("Fixed visible-light optical cavity", html)


if __name__ == "__main__":
    unittest.main()
