# Phase 11 — Global environment

This phase extends the existing Three.js geographical globe. The original thirteen
independent Plotly laboratory experiments remain unchanged.

## Layer controls

The original land, country boundaries, graticule and atmosphere switches remain.
The additional environment controls toggle three exaggerated atmospheric
illustrations, fixed dipole-like strokes and an aligned reference axis.

The three atmospheric bands are illustrative lower, middle and upper air, not
calibrated atmospheric layer boundaries, density or altitude profiles. The
magnetic strokes are a stylized symmetric drawing, not evaluated field lines,
magnetic field strengths or an epoch-dependent geomagnetic model. Their axis
is aligned with the geographic axis for clarity. They are off by default.

## Camera

Overview provides a wider view for the outer strokes. Equatorial, North pole
and South pole provide fixed viewpoints. Reset returns to the original camera.
The camera and selected layers remain in the mounted iframe when switching
between the global environment and laboratory.

## Run

```bash
source .venv/bin/activate
npm install
npm run check
npm test
python app.py --port 8050
```

Open the existing forwarded port at http://localhost:8050 and select
Global environment · 3D. No new dependencies are introduced.

## Validation

```bash
python -m unittest discover -s tests -v
npm test
```

JavaScript tests verify the schematic mesh structure, finite vertices, symmetry,
reference axis and camera presets. The existing browser smoke test exercises
the new controls and verifies their persistence after changing modes.
Manually verify the visibility of each layer and framing of the four presets.

The environmental overlays contain no event source, physical atmospheric or
magnetic-field parameters, radiation transport, EMP calculations or geographical
impact estimates.
