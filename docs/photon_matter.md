# Phase 6 — Photon–matter energy budgets

Two independent textbook demonstrations complement the existing Compton scene.

## Photoelectric effect

The idealized metal has an illustrative work function of 2 eV. For a single
photon with energy E, the maximum emitted-electron kinetic energy is E minus
the work function when E is at least the work function. Below threshold,
single-photon emission is not energetically possible. This is not a prediction
of absorption, yield, or actual electron energy distribution.

## Two-photon pair production

Two equal opposing photons are considered in their centre-of-momentum frame.
The total initial momentum is zero. Each photon must have energy at least the
electron rest energy (about 511 keV) for an electron–positron pair to be
kinematically allowed. The total kinetic energy is the total initial photon
energy minus the two rest energies. At the threshold the available kinetic
energy is zero. Kinematic permission is not a prediction of occurrence.

This is a two-photon classroom example, not pair production in the field of a
nucleus. The diagrams do not calculate interaction rates, transport, atmospheric
effects, or particle trajectories.

## Dashboard

Run `python app.py --port 8050` and open the forwarded port in your browser.
Select either new scene from the sidebar, then change the photon energy using
its Plotly slider. The left panel illustrates the threshold; the right panel
shows conditional energy accounting. The grey bar below threshold is unallocated
incoming energy, not an assertion about reflection or transmission.

The scenes are independent. There is no shared simulation state or source.

## Tests

```bash
python -m unittest discover -s tests -p 'test_photon_matter.py' -v
python -m unittest discover -s tests -v
```

Check below, at and above threshold in both scenes, and verify that the
right-hand energy bars sum to the incoming energy.
