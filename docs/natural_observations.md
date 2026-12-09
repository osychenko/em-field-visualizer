# Phase 20 — Historical natural geomagnetic observations

Open Global environment · 3D and expand Natural space weather · historical
observations below the globe. The new panel plots 24 three-hour planetary Kp
records and three daily Ap records for 10–12 May 2024 UTC. It includes a daily
summary and source links. Plotly provides hover, pan and zoom. All data are
bundled locally; no network request or additional dependency is required.

## Provenance

GFZ Data Services, Matzka et al. (2021), Geomagnetic Kp index,
https://doi.org/10.5880/Kp.0001, CC BY 4.0. This small snapshot was
transcribed from the three SpaceWeatherTracker daily tables attributed
to GFZ; the primary GFZ JSON endpoint was inaccessible during preparation.
The original daily table URLs are stored with the data. The conventional
Kp notation is preserved as integer thirds; plots divide by three.
Daily Ap values are copied as published, not derived from rounded Kp.
NASA CCMC event context: https://ccmc.gsfc.nasa.gov/storms/may2024/.

Kp and Ap are planetary activity indices, not local electric or magnetic
field magnitudes. Neither index defines an affected geographical region.
The globe remains schematic and is not driven by these observations.
No atmospheric density profile, spatial field model, radiation transport,
source model or coupled effects calculation is added in this phase.

## Test

```bash
python -m unittest discover -s tests -p test_natural_observations.py -v
python -m unittest discover -s tests -v
python app.py --port 8050
```

Check that the globe and the observations panel both appear, that the
chart has 24 and 3 bars respectively, and that source links resolve.
