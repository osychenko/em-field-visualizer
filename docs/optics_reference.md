# Phase 15 — Visible-light laboratory references

The experiment framework gains an independent fixed-case optics reference suite.
It reuses the Phase 14 CLI, JSON format and reporting conventions.

```bash
python -m simulation optics --output results/optics-reference.json --html results/optics-reference.html
python -m unittest discover -s tests -p test_optics_reference.py -v
```

## Scientific checks

- Three visible wavelengths (450, 532, 633 nm): photon energy and frequency
  using exact SI constants, compared with rounded textbook energy values.
- Ideal linear polarizer: normalized transmitted intensity versus five fixed
  angles, compared with known analytical values and bounded between zero and one.
- Composite midpoint integration: mean normalized transmitted intensity over
  a fixed angular interval, compared with the analytical integral; successive
  grid refinement should yield second-order convergence.

The suite is deterministic, single-process, and deliberately small. Parallel
execution would not improve such a tiny workload. No new dependencies are
required. PASS means all five numerical regression checks met their stated
tolerances. These are analytical classroom references, not experimental
instrument calibration or a validated transport model.

The dashboard is unchanged. This scope excludes gamma transport, secondary
charged-particle yields, coupled electromagnetic effects and geographical
impact calculations. It does not implement a Compton or electron-dynamics
solver.
