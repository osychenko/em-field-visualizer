import unittest
import numpy as np
from magnetosphere_visualization import (schematic_ring, mirror_story,
                                         build_belts, build_mirror)
from app import create_app


class MagnetosphereTests(unittest.TestCase):
    def test_schematic_mesh_shape(self):
        x,y,z = schematic_ring(2,.3,.4)
        self.assertEqual(x.shape,(41,101))
        self.assertEqual(x.shape,y.shape)
        self.assertEqual(x.shape,z.shape)
        self.assertTrue(np.all(np.isfinite([x,y,z])))

    def test_mesh_closes(self):
        for component in schematic_ring(2,.3,.4):
            np.testing.assert_allclose(component[:,0],component[:,-1],atol=1e-12)
            np.testing.assert_allclose(component[0,:],component[-1,:],atol=1e-12)

    def test_storyboard_reversals(self):
        labels,p = mirror_story()
        self.assertEqual(len(labels),len(p))
        self.assertGreater(p[2],p[1])
        self.assertGreater(p[2],p[3])
        self.assertLess(p[6],p[5])
        self.assertLess(p[6],p[7])
        self.assertEqual(p[0],p[4])

    def test_frames_target_only_view_reference(self):
        fig=build_belts()
        self.assertEqual(len(fig.data),5)
        self.assertEqual(len(fig.frames),37)
        self.assertTrue(all(tuple(frame.traces)==(4,) for frame in fig.frames))
        self.assertEqual(len(fig.frames),len(fig.layout.sliders[0].steps))

    def test_storyboard_frames(self):
        fig=build_mirror()
        labels,positions=mirror_story()
        self.assertEqual(len(fig.frames),len(positions))
        for i,frame in enumerate(fig.frames):
            self.assertEqual(tuple(frame.traces),(9,))
            self.assertEqual(frame.data[0].x[0],positions[i])
            self.assertEqual(frame.data[0].text[0],labels[i])

    def test_dashboard_pages(self):
        client=create_app().server.test_client()
        for scene in ("belts","mirror"):
            response=client.get("/experiments/"+scene)
            self.assertEqual(response.status_code,200)
            self.assertIn(b"Plotly.addFrames",response.data)
            self.assertIn(b"/plotly-local.js",response.data)


if __name__=="__main__":
    unittest.main()
