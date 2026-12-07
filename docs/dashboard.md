# Unified dashboard (Phase 5)

The dashboard offers thirteen independent experiments and a common browser interface.
Phase 10 adds grouped laboratory navigation and an optional persistent Three.js globe.
See [rendering and navigation](rendering.md) for npm installation and browser tests.
It reuses the existing Plotly figure builders; each scene remains physically
independent. Existing standalone HTML-generation commands still work.

## Remote VS Code

From the repository root:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python app.py --port 8050
```

Forward port 8050 in VS Code and open http://localhost:8050. The development
server binds to loopback, not a public interface. If the port is occupied, choose
another port and forward that one. Stop with Ctrl+C.

Select an experiment in the sidebar. For electron dynamics, adjust pitch and
relative field and click Apply parameters. Existing Plotly play/pause and time
controls remain inside the viewport. The camera resets on scene change or apply.
The Compton, photoelectric and two-photon pair production sliders remain inside
their respective plots. See [photon–matter interactions](photon_matter.md).
The dipole scene has a viewing-section slider and the polarization scene has
playback and phase controls. See [radiation and polarization](radiation.md).
The natural belts scene has a viewing reference slider; the separate magnetic
mirror scene has storyboard playback. See [natural magnetosphere](magnetosphere.md).
The ionization and charge separation scenes offer qualitative stage sliders;
the conductivity scene now has switch and illustrative drift playback controls. See [qualitative electrodynamics](qualitative_electrodynamics.md).

The scene documents load local Plotly JavaScript from the same server (no CDN).
An eight-entry in-memory cache stores generated standalone visualizations. No
database, stored simulation grid, or GPU is required on the server. Browser
rendering uses WebGL for 3D scenes.

## Validation

```bash
python -m unittest discover -s tests -v
```

Tests cover routing, parameter validation, figure builders, native frame
serialization and the Dash callback. Manually check camera rotation, animation,
Compton slider and electron parameter updates in your browser.

The atmosphere remains schematic; the application does not couple experiments
or predict weapon effects.
