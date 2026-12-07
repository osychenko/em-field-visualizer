import base64
import json
import unittest

from app import create_app
from simulation.scientific_dashboard import parse_report, decode_upload, build_figure, MAX_BYTES
from simulation.benchmarks.optics import run_optics
from simulation.benchmarks.optical_reference import run_reference
from simulation.benchmarks.optical_uncertainty import run_uncertainty
from simulation.experiment import run_detector
from simulation.configuration import DetectorConfig


class ScientificDashboardTests(unittest.TestCase):
    def test_supported_reports(self):
        for report in (run_detector(DetectorConfig()),run_optics(),run_reference(),run_uncertainty()):
            with self.subTest(kind=report["experiment_id"]):
                raw=json.dumps(report).encode()
                checked=parse_report(raw)
                self.assertEqual(checked,report)
                self.assertGreater(len(build_figure(checked).data),0)
                self.assertEqual(decode_upload("data:application/json;base64,"+base64.b64encode(raw).decode()),report)

    def test_reject_invalid(self):
        for raw in (b"[]",b"{}",b'{"schema_version":1,"experiment_id":"unknown"}',
                    b'{"a":NaN}',b'{"a":1,"a":2}',b"x"*(MAX_BYTES+1)):
            with self.subTest(raw=raw[:40]),self.assertRaises(ValueError):
                parse_report(raw)

    def test_reject_plot_text(self):
        report=run_optics()
        report["result"]["photons"][0]["energy_ev"]="not numeric"
        with self.assertRaises(ValueError):
            parse_report(json.dumps(report).encode())

    def test_layout(self):
        app=create_app()
        client=app.server.test_client()
        self.assertIn("science-workspace",str(client.get("/_dash-layout").get_json()))
        self.assertIn("science-data",str(client.get("/_dash-dependencies").get_json()))


if __name__=="__main__":
    unittest.main()
