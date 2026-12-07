# Phase 16 — Published visible-light refractometry comparison

The fixed dataset contains six measured fused-silica refractive indices
corrected to 20 C, and the corresponding published Malitson values.
Source: B.J. Frey and D.B. Leviton, CHARMS: The Cryogenic, High-Accuracy
Refraction Measuring System, NASA NTRS 20040171401, Table 4, printed page 9.
https://ntrs.nasa.gov/citations/20040171401

Data are transcribed from the searchable PDF table. The image preview
was unavailable at retrieval. The measured column and reference column
remain distinct; no coefficients are fitted and the reference values
are not recalculated by this program.

```bash
python -m simulation optical-reference --output results/optical-reference.json --html results/optical-reference.html
python -m unittest discover -s tests -p test_optical_reference.py -v
```

The report contains bias, MAE, RMSE, largest absolute residual, relative
errors and provenance including the SHA-256 of the bundled dataset.
Residual sign is measured minus published reference. The comparison
uses a descriptive bound of 3e-5, the sum of the reported visible
measurement accuracy scale (1e-5) and interspecimen variability (2e-5).
This is an engineering check, not a confidence interval or standard
uncertainty. Per-point uncertainties and correlations are not known;
no chi-square, z-scores or statistical significance is claimed.

This is an independent optical metrology data-analysis example. It does
not validate the earlier optics code against these measurements, since
that code calculates different quantities. It does not implement a
new physical solver, radiation transport, or EMP predictions.
