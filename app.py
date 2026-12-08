#!/usr/bin/env python3
"""Unified dashboard of independent educational physics experiments."""
import argparse
from functools import lru_cache
from urllib.parse import urlencode

from dash import Dash, Input, Output, State, dcc, html
from flask import Response, abort, request
import plotly.io as pio

import geomagnetic_visualization as geomagnetic
import photon_visualization as photon
import compton_visualization as compton
import electron_visualization as electron
import photon_matter_visualization as matter
import radiation_visualization as radiation
import magnetosphere_visualization as magnetosphere
import qualitative_electrodynamics as qualitative
from globe_web import register_globe
from simulation.scientific_dashboard import scientific_workspace, register_scientific
from simulation.benchmarks.optical_cavity import cavity_figure
from simulation.natural_observations import observations_panel

EXPERIMENTS = {
    "earth": ("Earth and magnetic dipole",
              "Explore ideal dipole geometry and a schematic atmosphere. Toggle layers using the legend."),
    "photon": ("Photon propagation",
               "A normalized laboratory visible-light pulse in vacuum. Play the animation or scrub its time slider."),
    "compton": ("Compton scattering",
                "One laboratory X-ray photon and a free electron initially at rest. Explore the angle and energy transfer."),
    "photoelectric": ("Photoelectric effect",
                      "Idealized metal photoemission: compare photon energy with a fixed work function."),
    "pair": ("Two-photon pair production",
              "Explore conditional energy accounting for two equal opposing photons, independently of other experiments."),
    "dipole": ("Classical dipole radiation",
                "Rotate a viewing section of a fixed normalized angular power pattern."),
    "polarization": ("Electromagnetic polarization",
                     "Independent normalized plane wave: compare the electric and magnetic field orientations."),
    "belts": ("Natural radiation belts",
              "Explore fixed schematic inner and outer belt geometry; not measured boundaries."),
    "mirror": ("Magnetic mirroring",
               "Step through an independent laboratory storyboard of a guiding centre reversing in a stronger field."),
    "ionization": ("Gas ionization",
                   "Independent single-atom storyboard showing a bound electron and a free electron."),
    "separation": ("Charge separation",
                   "Qualitative electrostatic polarization of a neutral classroom object."),
    "conductivity": ("Electrical conductivity",
                    "Compare an open and closed classroom circuit."),
    "optical-cavity": ("Numerical optical cavity",
                       "A fixed visible-light standing mode with calculated time evolution and exact reference. Play or scrub the time slider."),
    "electron": ("Electron dynamics",
                 "An independent normalized classroom particle in a uniform magnetic field. Change pitch and field, then apply."),
}
DEFAULT_SCENE = "earth"
GROUPS = {
    "Global environment": ("earth", "belts"),
    "Photon and matter": ("photon", "compton", "photoelectric", "pair", "ionization"),
    "Fields and charged particles": ("electron", "mirror", "dipole", "polarization"),
    "Classroom electricity": ("separation", "conductivity"),
    "Numerical optics": ("optical-cavity",),
}


def experiment_options():
    return [
        {"value": key, "label": html.Span([
            html.Span(group, className="category-heading") if index == 0 else None,
            html.Span(EXPERIMENTS[key][0])
        ])}
        for group, keys in GROUPS.items()
        for index, key in enumerate(keys)
    ]


def electron_parameters(pitch, field):
    """Validate and quantize the classroom controls to bound cache keys."""
    import math
    a, b = float(pitch), float(field)
    if not math.isfinite(a) or not math.isfinite(b) or not 0 <= a <= 90 or not 0.5 <= b <= 3:
        raise ValueError("Invalid pitch or relative field")
    return round(a, 2), round(b, 2)


def scene_url(scene, pitch=45, field=1):
    if scene not in EXPERIMENTS:
        raise ValueError("Unknown experiment")
    path = "/experiments/" + scene
    if scene == "electron":
        a, b = electron_parameters(pitch, field)
        path += "?" + urlencode({"pitch": a, "field": b})
    return path


def build_scene(scene, pitch=45, field=1):
    """Dispatch independent models; no inter-experiment state or transport."""
    if scene == "earth":
        fig = geomagnetic.build_figure()
    elif scene == "photon":
        fig = photon.build_figure()
    elif scene == "compton":
        fig = compton.build()
    elif scene == "photoelectric":
        fig = matter.build_photoelectric()
    elif scene == "pair":
        fig = matter.build_pair()
    elif scene == "dipole":
        fig = radiation.build_dipole()
    elif scene == "polarization":
        fig = radiation.build_polarization()
    elif scene == "belts":
        fig = magnetosphere.build_belts()
    elif scene == "mirror":
        fig = magnetosphere.build_mirror()
    elif scene in ("ionization", "separation", "conductivity"):
        fig = qualitative.build(scene)
    elif scene == "optical-cavity":
        fig = cavity_figure()
    elif scene == "electron":
        a, b = electron_parameters(pitch, field)
        fig = electron.build(a, b)
    else:
        raise ValueError("Unknown experiment")
    fig.update_layout(autosize=True, height=None, width=None)
    return fig


@lru_cache(maxsize=8)
def render_scene(scene, pitch=45, field=1):
    """Cache only the selected standalone scene, not coupled simulations."""
    fig = build_scene(scene, pitch, field)
    # Keep native Plotly frame registration and controls in a separate document.
    # A local shared JS endpoint avoids embedding the library in every response.
    document = pio.to_html(fig, include_plotlyjs="/plotly-local.js",
                           full_html=True, auto_play=False,
                           default_width="100%", default_height="100%",
                           config={"responsive": True, "displaylogo": False,
                                   "scrollZoom": True})
    return document.replace("<head>", "<head><style>html,body{height:100%;margin:0;background:#111b2b}body>div{height:100%}</style>", 1)


def create_app():
    app = Dash(__name__, title="EM Field Visualizer", update_title=None)
    server = app.server
    register_globe(server)

    @server.get("/plotly-local.js")
    def plotly_js():
        from plotly.offline import get_plotlyjs
        return Response(get_plotlyjs(), mimetype="application/javascript",
                        headers={"Cache-Control": "public, max-age=3600"})

    @server.get("/experiments/<scene>")
    def experiment(scene):
        if scene not in EXPERIMENTS:
            abort(404)
        try:
            if scene == "electron":
                a, b = electron_parameters(request.args.get("pitch", 45),
                                           request.args.get("field", 1))
            else:
                a, b = 45, 1
        except (ValueError, TypeError):
            abort(400, description="Invalid classroom parameters")
        return Response(render_scene(scene, a, b), mimetype="text/html")

    app.layout = html.Main([
        html.Header([
            html.Div("INTERACTIVE PHYSICS LAB", className="eyebrow"),
            html.H1("EM Field Visualizer"),
            html.P("Independent experiments in electromagnetism and particle physics."),
            dcc.RadioItems(id="view-mode", value="lab", options=[
                {"label": "Physics laboratory", "value": "lab"},
                {"label": "Global environment · 3D", "value": "globe"},
                {"label": "Animated laboratory · 3D", "value": "player"},
                {"label": "Scientific experiments", "value": "science"}
            ], className="mode-options")
        ]),
        html.Div([
            html.Aside([
                html.H2("Experiments"),
                dcc.RadioItems(id="experiment", options=experiment_options(),
                    value=DEFAULT_SCENE, className="experiment-options"),
                html.Hr(),
                html.Div(id="electron-controls", style={"display": "none"}, children=[
                    html.H3("Classroom parameters"),
                    html.Label("Initial pitch angle (degrees)"),
                    dcc.Slider(id="pitch", min=0, max=90, step=5, value=45,
                               marks={0:"0",45:"45",90:"90"}),
                    html.Label("Relative magnetic field"),
                    dcc.Slider(id="field", min=.5, max=3, step=.1, value=1,
                               marks={.5:".5",1:"1",2:"2",3:"3"}),
                    html.Button("Apply parameters", id="apply", n_clicks=0),
                    html.P("Applying restarts this experiment.", className="hint")
                ]),
                html.P("Scenes are independent and use schematic or normalized geometry where indicated.",
                       className="hint"),
                html.P("No atmospheric radiation transport, nuclear source model or effects prediction.",
                       className="hint")
            ], className="sidebar"),
            html.Section([
                html.H2(id="scene-title", children=EXPERIMENTS[DEFAULT_SCENE][0]),
                html.P(id="scene-description", children=EXPERIMENTS[DEFAULT_SCENE][1]),
                html.Iframe(id="viewport", src=scene_url(DEFAULT_SCENE),
                            title="Interactive experiment", className="viewport")
            ], className="stage")
        ], id="lab-workspace", className="workspace"),
        html.Section([
            html.H2("Global environment"),
            html.P("Geographical Earth with independently selectable map and schematic environmental layers."),
            html.Iframe(id="globe-viewport", src="/globe", title="Interactive geographical Earth",
                        className="viewport"),
            observations_panel()
        ], id="globe-workspace", className="stage", style={"display": "none"}),
        html.Section([
            html.H2("Animated laboratory"),
            html.P("Independent classroom scenes with shared playback and camera controls."),
            html.Iframe(id="player-viewport", src="/lab-player", title="Animated physics laboratory",
                        className="viewport")
        ], id="player-workspace", className="stage", style={"display": "none"}),
        scientific_workspace()
    ])

    @app.callback(Output("viewport", "src"), Output("scene-title", "children"),
                  Output("scene-description", "children"),
                  Output("electron-controls", "style"),
                  Input("experiment", "value"), Input("apply", "n_clicks"),
                  State("pitch", "value"), State("field", "value"))
    def select_experiment(scene, clicks, pitch, field):
        label, description = EXPERIMENTS[scene]
        return (scene_url(scene, pitch, field), label, description,
                {"display": "block" if scene == "electron" else "none"})

    @app.callback(Output("lab-workspace", "style"), Output("globe-workspace", "style"),
                  Output("player-workspace", "style"), Output("science-workspace", "style"),
                  Input("view-mode", "value"))
    def switch_mode(mode):
        return tuple({} if mode == key else {"display": "none"}
                     for key in ("lab", "globe", "player", "science"))

    register_scientific(app)
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8050)
    args = parser.parse_args()
    create_app().run(host="127.0.0.1", port=args.port, debug=False)
