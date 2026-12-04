import unittest
import numpy as np
from photon_matter_visualization import (
    WORK_FUNCTION_EV, ELECTRON_REST_KEV, photoelectric_budget,
    pair_budget, build_photoelectric, build_pair,
)
from app import create_app


class PhotonMatterTests(unittest.TestCase):
    def test_photoelectric_threshold(self):
        self.assertEqual(photoelectric_budget(1), (False,0,0))
        self.assertEqual(photoelectric_budget(WORK_FUNCTION_EV), (True,WORK_FUNCTION_EV,0))
        self.assertEqual(photoelectric_budget(3), (True,2,1))

    def test_photoelectric_conservation(self):
        for energy in np.linspace(2,5,21):
            allowed,cost,kinetic = photoelectric_budget(energy)
            self.assertTrue(allowed)
            self.assertAlmostEqual(cost+kinetic,energy)

    def test_pair_threshold(self):
        self.assertEqual(pair_budget(500), (False,0,0))
        self.assertEqual(pair_budget(ELECTRON_REST_KEV),
                         (True,2*ELECTRON_REST_KEV,0))

    def test_pair_conservation(self):
        for energy in np.linspace(ELECTRON_REST_KEV,800,21):
            allowed,rest,kinetic = pair_budget(energy)
            self.assertTrue(allowed)
            self.assertAlmostEqual(rest+kinetic,2*energy)
            self.assertGreaterEqual(kinetic,0)

    def test_invalid_energy(self):
        for budget in (photoelectric_budget,pair_budget):
            for energy in (-1,float("nan"),float("inf")):
                with self.assertRaises(ValueError):
                    budget(energy)

    def test_figures_and_energy_bars(self):
        for builder,factor in ((build_photoelectric,1),(build_pair,2)):
            fig=builder()
            self.assertEqual(len(fig.data),3)
            self.assertEqual(len(fig.frames),len(fig.layout.sliders[0].steps))
            for frame in fig.frames:
                self.assertEqual(tuple(frame.traces),(1,2))
                self.assertAlmostEqual(sum(frame.data[1].y),factor*frame.data[0].x[0])
                self.assertEqual(frame.data[1].xaxis,"x2")
                self.assertEqual(frame.data[1].yaxis,"y2")

    def test_dashboard_pages(self):
        client=create_app().server.test_client()
        for scene in ("photoelectric","pair"):
            response=client.get("/experiments/"+scene)
            self.assertEqual(response.status_code,200)
            self.assertIn(b"Plotly.addFrames",response.data)
            self.assertIn(b"/plotly-local.js",response.data)


if __name__=="__main__":
    unittest.main()
