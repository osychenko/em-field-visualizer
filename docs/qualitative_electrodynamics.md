# Phase 9 — Qualitative electrodynamics

Three independent classroom illustrations complement the photon, particle and wave scenes.
They introduce concepts relevant to atmospheric electricity without representing an
atmospheric event or coupling the experiments.

## Gas ionization

A simplified one-electron atom illustrates a bound electron, energy supplied to the
atom, and the final positive ion and free electron. Charge is conserved. The drawing
is symbolic, not a classical orbit or a calculation of ionization probabilities.

## Charge separation

An initially neutral object is shown before and after electrostatic polarization.
Equal numbers of positive and negative symbols remain in the object. Their positions
are illustrative, not a solution for the electric field or charge density.

## Electrical conductivity

A classroom circuit shows an open and closed switch. Mobile carriers remain present
in both states; closing the conducting path permits current when a source is connected.
The Phase 10 circuit adds a battery, resistor, directional arrows and illustrative electron drift.
The diagram does not calculate current, conductivity, transient waveforms or radiation.

## Usage

Start the usual dashboard:

```bash
python app.py --port 8050
```

Select Gas ionization or Charge separation and use the storyboard slider. Select
Electrical conductivity and use Open switch, Close & show drift or Pause.
The steps and drift animation are conceptual, not physical time.

```bash
python -m unittest discover -s tests -p 'test_qualitative_electrodynamics.py' -v
python -m unittest discover -s tests -v
```

The tests cover schematic charge balance, stage ordering and content, circuit
continuity, slider/frame mapping and the actual dashboard routes.

No nuclear sources, atmospheric transport, physical transient currents, EMP
waveforms or effects predictions are included.
