# Phase 8 — Natural belts and magnetic mirroring

## Natural radiation belts

The natural Van Allen belts are regions of trapped energetic charged particles.
The inner belt is commonly associated with energetic protons and the outer
belt with energetic electrons, although both populations are more complicated
and vary with space weather.

This scene shows a stylized Earth and two fixed translucent toroidal shapes.
The shape dimensions are artistic, not measured boundaries, altitude estimates,
particle density, flux or radiation dose. The magnetic axis is idealized.
The angle slider rotates a visual reference spoke, not a particle trajectory.
Rotate the 3D view and toggle the belt layers in the legend.

## Magnetic mirroring

Charged particles can spiral about a magnetic field line. In a slowly varying
static magnetic field, motion can exchange parallel and perpendicular kinetic
energy while conserving total kinetic energy. Under appropriate conditions,
the parallel motion reverses in a stronger field region.

The separate laboratory storyboard illustrates this reversal between two
stronger-field regions. The eight positions and converging lines are schematic;
the slider advances story steps, not physical time. It does not integrate an
orbit, calculate mirror points or model drift. Gyromotion is already illustrated
in the independent electron dynamics scene.

The scenes are not coupled to radiation sources or the Earth model for transport,
injection, artificial belt formation, lifetime or damage calculations.

## Run and validate

```bash
python app.py --port 8050
python -m unittest discover -s tests -p 'test_magnetosphere.py' -v
```

Select Natural radiation belts or Magnetic mirroring in the dashboard. Verify
that the two belt layers toggle, the reference slider works and the laboratory
story steps reverse at both ends. Test Play steps, Pause and Reset.
