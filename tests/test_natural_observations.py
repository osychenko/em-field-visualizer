import unittest

from app import create_app
from simulation.natural_observations import load_observations, kp_label, observations_figure


class NaturalObservationsTests(unittest.TestCase):
    def test_fixed_archive(self):
        data = load_observations()
        self.assertEqual(sum(len(d["kp_thirds"]) for d in data["days"]), 24)
        self.assertEqual([max(d["kp_thirds"]) for d in data["days"]], [26,27,21])
        self.assertEqual([d["ap"] for d in data["days"]], [105,271,53])
        self.assertEqual(data["source"]["license"], "CC BY 4.0")

    def test_notation(self):
        self.assertEqual(kp_label(26), "9-")
        self.assertEqual(kp_label(27), "9o")
        self.assertEqual(kp_label(25), "8+")

    def test_charts(self):
        fig = observations_figure(load_observations())
        self.assertEqual(len(fig.data[0].x), 24)
        self.assertEqual(len(fig.data[1].x), 3)
        self.assertEqual(max(fig.data[0].y), 9)
        self.assertEqual(list(fig.data[1].y), [105,271,53])

    def test_globe_integration(self):
        app = create_app()
        response = app.server.test_client().get("/_dash-layout")
        self.assertEqual(response.status_code, 200)
        layout = str(response.get_json())
        self.assertIn("natural-observations-graph", layout)
        self.assertIn("globe-viewport", layout)


if __name__ == "__main__":
    unittest.main()
