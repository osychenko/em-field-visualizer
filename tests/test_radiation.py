import unittest
import numpy as np
from radiation_visualization import (angular_pattern, dipole_surface, wave_fields,
                                     build_dipole, build_polarization)
from app import create_app


class RadiationTests(unittest.TestCase):
    def test_dipole_limiting_angles(self):
        np.testing.assert_allclose(angular_pattern(np.array([0,np.pi/2,np.pi])),
                                   [0,1,0],atol=1e-12)

    def test_pattern_symmetry(self):
        theta = np.linspace(0,np.pi,101)
        np.testing.assert_allclose(angular_pattern(theta),angular_pattern(np.pi-theta),atol=1e-12)
        self.assertTrue(np.all(angular_pattern(theta)>=0))
        self.assertTrue(np.all(angular_pattern(theta)<=1))

    def test_surface_represents_relative_power(self):
        x,y,z,p = dipole_surface()
        self.assertEqual(p.shape,(101,81))
        np.testing.assert_allclose(np.sqrt(x*x+y*y+z*z),p,atol=1e-12)

    def test_wave_transversality(self):
        e,b = wave_fields(np.linspace(0,4*np.pi,201),0.7)
        np.testing.assert_allclose(e[:,0],0)
        np.testing.assert_allclose(b[:,0],0)
        np.testing.assert_allclose(np.sum(e*b,axis=1),0)
        np.testing.assert_allclose(e[:,1],b[:,2])

    def test_wave_energy_direction(self):
        e,b = wave_fields(np.linspace(0,4*np.pi,201),0.7)
        direction = np.cross(e,b)
        self.assertTrue(np.all(direction[:,0]>=0))
        np.testing.assert_allclose(direction[:,1:],0)
        self.assertGreater(np.max(direction[:,0]),0.99)

    def test_phase_translation(self):
        x = np.linspace(0,4*np.pi,201)
        for actual, expected in zip(wave_fields(x,1),wave_fields(x-1,0)):
            np.testing.assert_allclose(actual,expected)

    def test_figures_and_frames(self):
        for builder, count, targets in [(build_dipole,37,(2,)),(build_polarization,61,(1,2))]:
            fig=builder()
            self.assertEqual(len(fig.frames),count)
            self.assertEqual(len(fig.layout.sliders[0].steps),count)
            self.assertTrue(all(tuple(frame.traces)==targets for frame in fig.frames))

    def test_dashboard_pages(self):
        client=create_app().server.test_client()
        for scene in ("dipole","polarization"):
            response=client.get("/experiments/"+scene)
            self.assertEqual(response.status_code,200)
            self.assertIn(b"Plotly.addFrames",response.data)
            self.assertIn(b"/plotly-local.js",response.data)


if __name__=="__main__":
    unittest.main()
