import json
from pathlib import Path
import tempfile
import unittest

from detector_statistics import CASE_MEANS, benchmark, write_html


class DetectorStatisticsTests(unittest.TestCase):
    def test_worker_count_independence(self):
        serial = benchmark(trials=5000, seed=42, workers=1)
        self.assertEqual(serial, benchmark(trials=5000, seed=42, workers=2))

    def test_reference_moments(self):
        report = benchmark(trials=32768, seed=2026)
        self.assertEqual(report["schema_version"], 1)
        self.assertEqual(len(report["cases"]), len(CASE_MEANS))
        for case in report["cases"]:
            self.assertEqual(case["gates"], 32768)
            self.assertLess(abs(case["mean_z_score"]), 5)
            self.assertAlmostEqual(case["fano_factor"], 1, delta=0.06)
        json.dumps(report, allow_nan=False)

    def test_validation(self):
        for kwargs in ({"trials": 1}, {"trials": 1000001}, {"workers": 0},
                       {"workers": 9}, {"seed": -1}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                benchmark(**kwargs)

    def test_html_export(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.html"
            write_html(benchmark(trials=500), path)
            self.assertIn("Independent synthetic detector benchmark",
                          path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
