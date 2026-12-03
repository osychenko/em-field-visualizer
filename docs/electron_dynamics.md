# Phase 4: electron motion in a uniform magnetic field

This independent classroom demonstration uses an ideal uniform magnetic field along +z,
unit initial speed, normalized time and distance, and a negative test charge. The
nonrelativistic analytical solution illustrates circular, helical and straight-line
motion. It is not a radiation-transport, atmospheric or nuclear effects simulation.

## Run

From the repository root in an activated virtual environment:

```bash
pip install -r requirements.txt
python electron_visualization.py
python -m unittest discover -s tests -p 'test_electron_dynamics.py' -v
```

Open electron_visualization.html using the existing HTTP server and VS Code port
forwarding. The 3D figure has Play, Pause, Reset, a time slider, and legend toggles.

Change parameters when generating the HTML:

```bash
python electron_visualization.py --pitch 0 --field 1 --output electron_visualization.html
python electron_visualization.py --pitch 90 --field 2 --output electron_visualization.html
```

Pitch is measured from the +z direction; allowed values are 0–90 degrees. Relative
field is dimensionless, from 0.5 to 3. Regenerate and refresh to change these values;
the browser controls time only. The force vector is scaled for visibility and the
field lines are schematic. No real-world units or energy deposition are inferred.

The tests cover initial conditions, constant speed, perpendicular force, the sign
of the magnetic force, limiting trajectories, invalid input and animation structure.
Generated HTML can be recreated locally and should not be tracked in Git.
