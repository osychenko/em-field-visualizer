# Phase 7 — Radiation and polarization

Two independent normalized classroom scenes illustrate classical electrodynamics.

## Classical dipole radiation

The nonrelativistic electric-dipole angular power pattern is proportional to
sin²(theta), where theta is the angle from the fixed oscillation axis. The
plotted radius represents relative angular power, not distance, a wavefront,
field strength, or an affected region. The maximum is perpendicular to the
axis; the pattern vanishes along it. The azimuth slider rotates a viewing
section, not the source or its emission. The complete surface is axisymmetric.

## Electromagnetic polarization

A separate ideal linearly polarized plane wave in vacuum is shown with +x
propagation, E along y, and B along z. E and B are independently scaled to unit
amplitude for display. The phase slider illustrates translation, and the
normalized cross product points along +x wherever the fields are nonzero.
The curves are field values at positions, not particle trajectories.

The two scenes are not connected to each other or to the Earth model. They
omit physical source strength, atmospheric effects, collective emission,
radiation transport and damage prediction.

## Usage and validation

Start the usual dashboard:

```bash
python app.py --port 8050
```

Open the forwarded port and select Classical dipole radiation or Electromagnetic
polarization. Rotate the 3D view, change the dipole viewing section, and play
or scrub the polarization animation.

```bash
python -m unittest discover -s tests -p 'test_radiation.py' -v
python -m unittest discover -s tests -v
```

Tests check normalized angular limits and symmetry, surface radius, transverse
fields, energy-flow direction, phase translation, animation frames and actual
dashboard routes.
