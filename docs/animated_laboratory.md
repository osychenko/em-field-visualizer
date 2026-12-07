# Phase 12 — Animated laboratory

The dashboard has a third mode, **Animated laboratory · 3D**, alongside the
unchanged Plotly laboratory and global environment. This is a gradual rendering
migration, not a rewrite of the analytical models.

## Run

```bash
source .venv/bin/activate
npm run check
npm test
python -m unittest discover -s tests -v
python app.py --port 8050
```

If the optional npm dependencies were not installed in Phase 10, run
`npm install` first. There are no new dependencies. Open the forwarded port
8050 in your browser and choose Animated laboratory · 3D.

## Scenes

- **DC classroom circuit:** a recognizable battery, resistor and switch,
  animated markers on the straight upper conductor, and opposing arrows for
  electron drift and conventional current. Opening the switch stops the
  illustrative drift and leaves carriers present.
- **Transverse wave illustration:** the existing independently normalized
  electric and magnetic field curves redrawn in Three.js, with a fixed
  propagation axis. This is an analytical classroom illustration, not a
  wave-source or field propagation solver.

Use the experiment selector, Play, Pause, Reset, phase scrubber, playback
speed, and camera reset. Drag to rotate and scroll to zoom. Scene changes reset
the phase and dispose of old geometry. Mode changes preserve the mounted player.
Display phase is dimensionless, not physical simulation time. The player
pauses advancement while its viewport is hidden.

The Plotly versions and their analytical charts are still available in the
original Physics laboratory. Side-by-side chart integration is deferred to a
later refinement rather than duplicating the scientific calculations here.

## Implementation and tests

- `webgl/player-clock.js`: shared display-time controller.
- `webgl/lab-scenes.js`: independent classroom drawings.
- `webgl/lab-player.js`: scene lifecycle, camera, rendering and controls.
- `tests/player-clock.test.js`: five unit tests for the playback controller.
- `tools/browser_smoke.py`: checks both WebGL modes, playback, mode persistence
  and scene selection using Chromium.

If WebGL or npm assets are unavailable, the original Plotly laboratory remains
available. No coupled simulation, radiation transport, nuclear source,
physical effects prediction or geographical impact calculations are included.
