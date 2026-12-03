import unittest
import numpy as np
from electron_visualization import trajectory, build


class ElectronDynamicsTests(unittest.TestCase):
    def test_initial_conditions(self):
        p,v,f=trajectory([0],45,1)
        np.testing.assert_allclose(p,[[0,0,0]],atol=1e-12)
        np.testing.assert_allclose(v,[[2**-0.5,0,2**-0.5]],atol=1e-12)

    def test_energy_and_force(self):
        t=np.linspace(0,12,101)
        for a in (0,30,45,90):
            for b in (0.5,1,3):
                with self.subTest(pitch=a,field=b):
                    p,v,f=trajectory(t,a,b)
                    np.testing.assert_allclose(np.sum(v*v,axis=1),1,atol=1e-12)
                    np.testing.assert_allclose(np.sum(v*f,axis=1),0,atol=1e-12)
                    np.testing.assert_allclose(f,-np.cross(v,[0,0,b]),atol=1e-12)

    def test_parallel_motion(self):
        t=np.arange(4)
        p,v,f=trajectory(t,0,1)
        np.testing.assert_allclose(p,np.column_stack((0*t,0*t,t)),atol=1e-12)
        np.testing.assert_allclose(f,0,atol=1e-12)

    def test_perpendicular_motion_closes(self):
        p,v,f=trajectory([0,2*np.pi],90,1)
        np.testing.assert_allclose(p[0],p[1],atol=1e-12)
        np.testing.assert_allclose(v[0],v[1],atol=1e-12)

    def test_invalid_parameters(self):
        for a,b in ((-1,1),(91,1),(45,0),(45,4),(float("nan"),1)):
            with self.assertRaises(ValueError):
                trajectory([0],a,b)

    def test_animation(self):
        fig=build()
        self.assertEqual(len(fig.frames),161)
        self.assertEqual(len(fig.layout.sliders[0].steps),161)
        self.assertTrue(all(tuple(frame.traces)==(10,11,12,13) for frame in fig.frames))


if __name__=="__main__":
    unittest.main()
