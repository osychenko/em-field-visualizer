# em-field-visualizer
Interactive 3D visualization of electromagnetic fields and charged particle dynamics

## Interactive dashboard

Install the dependencies and start the local development server:

```bash
python -m pip install -r requirements.txt
python app.py --port 8050
```

Open http://localhost:8050 (forward port 8050 in VS Code Remote SSH if needed).

Choose between Earth and the ideal magnetic dipole, a laboratory light pulse,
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
