import unittest
from unittest.mock import patch
from app import create_app, scene_url, electron_parameters, build_scene, EXPERIMENTS, render_scene


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.server.test_client()

    def test_dashboard_and_layout(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        layout = self.client.get("/_dash-layout").get_json()
        self.assertIn("viewport", str(layout))
        self.assertIn("experiment", str(layout))

    def test_all_figures(self):
        for scene in EXPERIMENTS:
            with self.subTest(scene=scene):
                fig = build_scene(scene)
                self.assertGreater(len(fig.data), 0)
                if scene != "earth":
                    self.assertGreater(len(fig.frames), 0)

    def test_scene_routes(self):
        with patch("app.render_scene", return_value="<html>test</html>") as render:
            for scene in EXPERIMENTS:
                self.assertEqual(self.client.get(scene_url(scene)).status_code, 200)
            self.assertEqual(self.client.get("/experiments/unknown").status_code, 404)
            self.assertEqual(self.client.get("/experiments/electron?pitch=NaN").status_code, 400)
            self.assertEqual(self.client.get("/experiments/electron?field=0").status_code, 400)
            self.assertEqual(self.client.get(scene_url("electron",90,2)).status_code, 200)
            render.assert_called_with("electron",90,2)

    def test_parameter_validation(self):
        self.assertEqual(electron_parameters("45","1.5"), (45,1.5))
        self.assertEqual(scene_url("earth",None,None), "/experiments/earth")
        for a,b in [(91,1),(0,4),(float("nan"),1)]:
            with self.assertRaises(ValueError):
                electron_parameters(a,b)

    def test_html_includes_plotly_and_frames(self):
        page = render_scene("photon")
        self.assertIn("/plotly-local.js", page)
        self.assertIn("Plotly.addFrames", page)
        self.assertEqual(self.client.get("/plotly-local.js").status_code, 200)

    def test_dash_callback(self):
        key = next(iter(self.app.callback_map))
        payload = {
            "output": key,
            "outputs": [{"id":"viewport","property":"src"},
                        {"id":"scene-title","property":"children"},
                        {"id":"scene-description","property":"children"},
                        {"id":"electron-controls","property":"style"}],
            "inputs": [{"id":"experiment","property":"value","value":"electron"},
                       {"id":"apply","property":"n_clicks","value":1}],
            "state": [{"id":"pitch","property":"value","value":90},
                      {"id":"field","property":"value","value":2}],
            "changedPropIds":["apply.n_clicks"]
        }
        response = self.client.post("/_dash-update-component", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()["response"]
        self.assertEqual(data["viewport"]["src"], scene_url("electron",90,2))
        self.assertEqual(data["electron-controls"]["style"], {"display":"block"})


if __name__ == "__main__":
    unittest.main()
