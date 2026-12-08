# Optional Earth textures

Source: NASA/Goddard Space Flight Center Scientific Visualization Studio,
[Equirectangular Projected Earth for "LARGEST" (ID 3615)](https://svs.gsfc.nasa.gov/3615),
released September 21, 2009, visualization by Greg Shirah.
The Blue Marble Next Generation data is courtesy of Reto Stockli
(NASA/GSFC) and NASA's Earth Observatory.

- Clear: https://svs.gsfc.nasa.gov/vis/a000000/a003600/a003615/earth_noClouds.0330.jpg
- Cloudy: https://svs.gsfc.nasa.gov/vis/a000000/a003600/a003615/flat_earth03.jpg

Both are 2048 × 1024 equirectangular JPEGs, prepared for a film. The
cloudy composite is art-directed, not live weather; cloud appearance and
ocean color are artistic. The app switches between the two matching
composites rather than reconstructing 3D cloud geometry. NASA requests
the attribution above. See https://www.nasa.gov/nasa-brand-center/images-and-media/
for media usage guidelines.

The files are intentionally optional and not tracked in Git. From the
repository root run `python desktop/tools/fetch_earth_textures.py` or
download the two originals manually using the local names
`earth_clear.jpg` and `earth_cloudy.jpg` in this directory. The app checks
both image dimensions before using them. Without a valid pair, it shows
procedural art and labels it accordingly.
