# Phase 10 — Rendering and navigation

The Dash shell originally offered two modes. Phase 12 adds the optional
[animated laboratory](animated_laboratory.md) as a third mode. Physics laboratory preserves the thirteen
independent Plotly experiments, grouped by topic. Global environment opens a
separate Three.js globe that stays mounted when switching between modes.

## Installation

The existing Python-only installation still works for the laboratory. To enable
the optional WebGL globe, install Node.js (22 LTS or compatible) and npm, then run
from the repository root:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
npm install
npm run check
python app.py --port 8050
```

Forward port 8050 through VS Code Remote SSH as before. Open
http://localhost:8050 and select Global environment · 3D.

The browser downloads all JavaScript and geography from the same local server.
No external CDN, map token or internet connection is needed at runtime after
dependency installation. If npm assets are absent, the globe shows installation
instructions; the Plotly laboratory remains usable. A WebGL-capable browser is
required for the globe.

## Globe

Use the mouse or touch to rotate, zoom, reset the camera and toggle land,
country borders, graticule and a schematic atmospheric shell. This is a
stylized geographic sphere, not a satellite photographic texture, atmospheric
model or event prediction. Camera and layer state stay in the mounted iframe
while switching modes. Plotly remains the engine for scientific charts.
Phase 11 adds illustrative environment layers and camera presets; see
[global environment](global_environment.md).

Geography: [Natural Earth](https://www.naturalearthdata.com/) 1:110m data
distributed by [world-atlas](https://github.com/topojson/world-atlas) (2.0.2).
Natural Earth data are public domain. The rendering dependencies are
[Three.js](https://threejs.org/) (0.180.0),
[D3](https://d3js.org/) (7.9.0) and
[TopoJSON Client](https://github.com/topojson/topojson-client) (3.1.0).
These are pinned direct dependencies in package.json. npm generates a lockfile
on installation; it should be committed after validation for reproducible builds.

## Revised conductivity scene

The DC circuit includes a battery, resistor, switch, explicit electron-drift
and conventional-current directions, and a short illustrative drift sequence.
Open the switch or close it and show drift; Pause freezes the illustration.
The animation is not calibrated to physical time, current or carrier velocity.

## Tests

```bash
python -m unittest discover -s tests -v
npm run check
```

A separate GitHub Actions job installs npm dependencies and Chromium, checks
JavaScript syntax and uses Playwright to exercise the real globe and verify
that layer selection survives switching modes. To run it locally, install
Playwright and Chromium (optional), start the app in another terminal, and run:

```bash
python -m pip install playwright
python -m playwright install chromium
python tools/browser_smoke.py
```

Manual checks: coastline placement, globe camera, toggles, circuit playback,
all original Plotly scenes and fallback with no npm assets.

No explosion-specific source, gamma transport, EMP calculations, physical
impact regions or weapon-effect predictions are part of this phase.
