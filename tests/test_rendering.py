import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from app import create_app, GROUPS, EXPERIMENTS, experiment_options
from globe_web import ASSETS


class RenderingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=create_app()
        cls.client=cls.app.server.test_client()

    def test_group_partition(self):
        keys=[key for group in GROUPS.values() for key in group]
        self.assertEqual(len(keys),len(set(keys)))
        self.assertEqual(set(keys),set(EXPERIMENTS))
        self.assertEqual([o["value"] for o in experiment_options()],keys)

    def test_globe_assets(self):
        for path in ("globe.js","globe.css","environment.js","lab-player.js","lab-player.css","lab-scenes.js","player-clock.js"):
            with self.client.get("/globe-static/"+path) as result:
                self.assertEqual(result.status_code,200)
        self.assertEqual(self.client.get("/globe-vendor/package.json").status_code,404)
        self.assertEqual(self.client.get("/globe-static/../app.py").status_code,404)

    def test_missing_dependencies(self):
        with TemporaryDirectory() as root, patch("globe_web.VENDOR",Path(root)):
            response=self.client.get("/globe")
            self.assertEqual(response.status_code,503)
            self.assertIn(b"npm install",response.data)
            self.assertEqual(self.client.get("/lab-player").status_code,503)

    def test_globe_installed_routes(self):
        with TemporaryDirectory() as root, patch("globe_web.VENDOR",Path(root)):
            for asset in ASSETS:
                path=Path(root)/asset
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text("test fixture",encoding="utf-8")
            with self.client.get("/globe") as result:
                self.assertEqual(result.status_code,200)
                self.assertIn(b"canvas-host",result.data)
                for key in (b"lower-air",b"middle-air",b"upper-air",b"magnetic",b"axis",b"data-camera"):
                    self.assertIn(key,result.data)
            with self.client.get("/lab-player") as result:
                self.assertEqual(result.status_code,200)
                for key in (b"canvas-host",b'id="play"',b'id="phase"',b'id="scene"'):
                    self.assertIn(key,result.data)
            with self.client.get("/globe-vendor/three/build/three.module.js") as result:
                self.assertEqual(result.status_code,200)

    def test_mode_switch(self):
        key=next(k for k in self.app.callback_map if "globe-workspace.style" in k)
        payload={"output":key,"outputs":[{"id":"lab-workspace","property":"style"},
                 {"id":"globe-workspace","property":"style"},
                 {"id":"player-workspace","property":"style"}],
                 "inputs":[{"id":"view-mode","property":"value","value":"globe"}],
                 "state":[],"changedPropIds":["view-mode.value"]}
        response=self.client.post("/_dash-update-component",json=payload)
        self.assertEqual(response.status_code,200)
        data=response.get_json()["response"]
        self.assertEqual(data["lab-workspace"]["style"],{"display":"none"})
        self.assertEqual(data["globe-workspace"]["style"],{})
        layout=self.client.get("/_dash-layout").get_json()
        self.assertIn("globe-viewport",str(layout))
        self.assertIn("player-viewport",str(layout))
        self.assertEqual(data["player-workspace"]["style"],{"display":"none"})
        payload["inputs"][0]["value"]="player"
        data=self.client.post("/_dash-update-component",json=payload).get_json()["response"]
        self.assertEqual(data["player-workspace"]["style"],{})
        self.assertEqual(data["globe-workspace"]["style"],{"display":"none"})


if __name__=="__main__":
    unittest.main()
