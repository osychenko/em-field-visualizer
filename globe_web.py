"""Local asset routes for the optional geographical globe."""
from pathlib import Path
from flask import abort, send_from_directory, Response

ROOT = Path(__file__).resolve().parent
WEBGL = ROOT / "webgl"
VENDOR = ROOT / "node_modules"
ASSETS = {
    "three/build/three.module.js",
    "three/build/three.core.js",
    "three/examples/jsm/controls/OrbitControls.js",
    "d3/dist/d3.min.js",
    "topojson-client/dist/topojson-client.min.js",
    "world-atlas/countries-110m.json",
}


def register_globe(server):
    @server.get("/globe")
    def globe():
        if not all((VENDOR / asset).is_file() for asset in ASSETS):
            return Response(
                '<!doctype html><html lang="en"><meta charset="utf-8">'
                '<title>Globe setup</title><body style="background:#111b2b;color:#e5edf7;font:16px system-ui;padding:24px">'
                '<h2>Optional 3D globe is not installed</h2>'
                '<p>Run <code>npm install</code> in the repository root, then reload the dashboard. '
                'The existing Plotly experiments remain available.</p></body></html>',
                status=503, mimetype="text/html")
        return send_from_directory(WEBGL, "index.html")

    @server.get("/lab-player")
    def lab_player():
        required = {asset for asset in ASSETS if asset.startswith("three/")}
        if not all((VENDOR / asset).is_file() for asset in required):
            return Response(
                '<!doctype html><html lang="en"><meta charset="utf-8">'
                '<title>Animated lab setup</title><body style="background:#111b2b;color:#e5edf7;font:16px system-ui;padding:24px">'
                '<h2>Optional animated lab is not installed</h2>'
                '<p>Run <code>npm install</code> in the repository root, then reload. '
                'The Plotly laboratory remains available.</p></body></html>',
                status=503, mimetype="text/html")
        return send_from_directory(WEBGL, "lab-player.html")

    @server.get("/globe-static/<path:filename>")
    def globe_static(filename):
        if filename not in {"globe.js", "globe.css", "environment.js", "lab-player.js",
                            "lab-player.css", "lab-scenes.js", "player-clock.js"}:
            abort(404)
        return send_from_directory(WEBGL, filename)

    @server.get("/globe-vendor/<path:filename>")
    def globe_vendor(filename):
        if filename not in ASSETS:
            abort(404)
        return send_from_directory(VENDOR, filename)
