import unittest
from qualitative_electrodynamics import story, build
from app import create_app
from circuit_visualization import CLOSED_FRAMES, carrier_positions


class QualitativeElectrodynamicsTests(unittest.TestCase):
    def test_atom_charge_balance(self):
        for _,_,points in story("ionization"):
            signs=[-1 if s in ("bound electron","free electron") else 1 for _,_,s in points]
            self.assertEqual(sum(signs),0)

    def test_ionization_final_state(self):
        self.assertIn("bound electron",[p[2] for p in story("ionization")[0][2]])
        self.assertIn("free electron",[p[2] for p in story("ionization")[-1][2]])
        self.assertIn("positive ion",[p[2] for p in story("ionization")[-1][2]])

    def test_polarization_charge_balance(self):
        for _,_,points in story("separation"):
            self.assertEqual(len(points),8)
            self.assertEqual(sum(1 if s=="+" else -1 for _,_,s in points),0)

    def test_circuit_switch(self):
        fig=build("conductivity")
        self.assertEqual(list(fig.frames[0].data[0].y),[0,.35])
        self.assertEqual(list(fig.frames[1].data[0].y),[0,0])
        self.assertEqual(len(fig.frames[0].data[3].x),0)
        self.assertEqual(fig.frames[1].data[3].marker.symbol,"triangle-right")
        self.assertEqual(fig.frames[1].data[4].marker.symbol,"triangle-left")
        self.assertNotEqual(carrier_positions(1),carrier_positions(2))
        self.assertEqual(len(carrier_positions(0)),len(carrier_positions(1)))
        self.assertEqual(len(fig.frames),CLOSED_FRAMES+1)
        self.assertEqual(len(fig.layout.updatemenus[0].buttons),3)

    def test_frames_and_slider(self):
        for kind in ("ionization","separation"):
            with self.subTest(kind=kind):
                fig=build(kind)
                self.assertEqual(len(fig.frames),len(story(kind)))
                self.assertEqual(len(fig.frames),len(fig.layout.sliders[0].steps))
                for frame in fig.frames:
                    self.assertEqual(tuple(frame.traces),tuple(range(len(fig.data))))

    def test_unknown_scene(self):
        with self.assertRaises(ValueError):
            story("unknown")

    def test_dashboard_pages(self):
        client=create_app().server.test_client()
        for scene in ("ionization","separation","conductivity"):
            response=client.get("/experiments/"+scene)
            self.assertEqual(response.status_code,200)
            self.assertIn(b"Plotly.addFrames",response.data)
            self.assertIn(b"/plotly-local.js",response.data)


if __name__=="__main__":
    unittest.main()
