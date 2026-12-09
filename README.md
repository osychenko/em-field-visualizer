# em-field-visualizer
Interactive 3D visualization of electromagnetic fields and charged particle dynamics

## Interactive dashboard

Install the dependencies and start the local development server:

```bash
python -m pip install -r requirements.txt
python app.py --port 8050
```

Open http://localhost:8050 (forward port 8050 in VS Code Remote SSH if needed).

For the optional Three.js geographical globe, install Node.js and run
`npm install` in the repository root. See [rendering and navigation](docs/rendering.md)
for setup, local assets, geography attribution and browser tests.

Choose Physics laboratory or Global environment in the dashboard. The laboratory
includes Earth and the ideal magnetic dipole, a laboratory light pulse,
single-photon Compton scattering, photoelectric emission, two-photon pair production,
normalized electron motion, classical dipole radiation, electromagnetic
polarization, schematic natural radiation belts, magnetic mirroring, gas ionization,
charge separation, and electrical conductivity. These are
independent educational experiments. See [dashboard documentation](docs/dashboard.md)
for details, [electron dynamics](docs/electron_dynamics.md) for the analytical model,
[photon–matter interactions](docs/photon_matter.md) for the energy budgets,
[radiation and polarization](docs/radiation.md) for the classical wave diagrams,
[natural magnetosphere](docs/magnetosphere.md) for the belt and mirror illustrations,
and [qualitative electrodynamics](docs/qualitative_electrodynamics.md) for the classroom storyboards.

Run the regression tests with:

```bash
python -m unittest discover -s tests -v
```

The previous standalone visualization scripts remain available.

Phase 11 adds optional environmental illustrations and camera presets to the globe.
See [global environment](docs/global_environment.md) for controls and tests.

Phase 12 adds the optional [animated laboratory](docs/animated_laboratory.md),
a third dashboard mode with shared Three.js playback controls.

Phase 13 adds an independent [synthetic detector statistics benchmark](docs/detector_statistics.md) with reproducible Monte Carlo sampling and JSON/HTML reports.

Phase 14 introduces the [independent experiment framework](docs/experiment_framework.md) with structured reports, validation and serial/parallel comparisons.

Phase 14A adds standalone [generic Linux infrastructure diagnostics](docs/infrastructure_benchmark.md).

Phase 15 adds independent [visible-light laboratory references](docs/optics_reference.md) and numerical quadrature convergence checks.

Phase 16 adds a fixed [published visible-light refractometry comparison](docs/optical_reference.md) with provenance and descriptive residual statistics.

Phase 17 adds [synthetic optical measurement uncertainty](docs/optical_uncertainty.md), Monte Carlo reproducibility and deterministic convergence.

Phase 18 adds a [Scientific experiments dashboard mode](docs/scientific_dashboard.md) for precomputed educational reports.

Phase 19 adds a [fixed numerical optical cavity](docs/optical_cavity.md) with calculated temporal evolution and animated analytical comparison.

Phase 20 adds [historical natural geomagnetic observations](docs/natural_observations.md) alongside the globe.
