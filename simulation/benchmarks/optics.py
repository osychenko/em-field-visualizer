"""Fixed visible-light classroom reference experiments."""
from __future__ import annotations

import math
import platform
from pathlib import Path
from time import perf_counter

import numpy as np

# Exact SI definitions.
PLANCK = 6.62607015e-34
LIGHT_SPEED = 299792458
ELEMENTARY_CHARGE = 1.602176634e-19

# Fixed examples for a visible-light spectrometer classroom exercise.
WAVELENGTHS_NM = (450, 532, 633)
REFERENCE_ENERGIES_EV = (2.7552, 2.3305, 1.9587)
POLARIZER_ANGLES_DEG = (0, 30, 45, 60, 90)
REFERENCE_TRANSMISSIONS = (1.0, 0.75, 0.5, 0.25, 0.0)
RESOLUTIONS = (8, 16, 32, 64, 128)


def photon_references():
    rows = []
    for wavelength, reference in zip(WAVELENGTHS_NM, REFERENCE_ENERGIES_EV):
        frequency = LIGHT_SPEED/(wavelength*1e-9)
        energy = PLANCK*frequency/ELEMENTARY_CHARGE
        rows.append({"wavelength_nm": wavelength, "frequency_thz": frequency/1e12,
                     "energy_ev": energy, "rounded_reference_ev": reference,
                     "absolute_error_ev": abs(energy-reference)})
    return rows


def polarizer_references():
    rows = []
    for angle, reference in zip(POLARIZER_ANGLES_DEG, REFERENCE_TRANSMISSIONS):
        transmission = math.cos(math.radians(angle))**2
        rows.append({"angle_deg": angle, "relative_intensity": transmission,
                     "reference": reference, "absolute_error": abs(transmission-reference)})
    return rows


def midpoint_convergence():
    # Dimensionless mean relative transmission over a rotating ideal polarizer,
    # from zero to pi/3 radians. Compare composite midpoint quadrature to
    # the analytic mean of cos(theta)^2 over the same angular interval.
    upper = math.pi/3
    exact = 0.5 + math.sin(2*upper)/(4*upper)
    rows = []
    previous = None
    for n in RESOLUTIONS:
        angles = (np.arange(n, dtype=np.float64)+0.5)*(upper/n)
        numerical = float(np.mean(np.cos(angles)**2))
        error = abs(numerical-exact)
        order = math.log2(previous/error) if previous and error else None
        rows.append({"subintervals": n, "numerical": numerical, "reference": exact,
                     "absolute_error": error, "observed_order": order})
        previous = error
    return rows


def validate(result):
    checks = []

    def check(name, passed, observed, criterion):
        checks.append({"name": name, "passed": bool(passed), "observed": observed,
                       "criterion": criterion})

    photons = result["photons"]
    polarizer = result["polarizer"]
    convergence = result["quadrature"]
    check("visible_photon_references", len(photons) == len(WAVELENGTHS_NM)
          and all(r["absolute_error_ev"] < 0.0001 for r in photons),
          max(r["absolute_error_ev"] for r in photons), "maximum error < 0.0001 eV")
    check("polarizer_reference_values", len(polarizer) == len(POLARIZER_ANGLES_DEG)
          and all(r["absolute_error"] < 1e-12 for r in polarizer),
          max(r["absolute_error"] for r in polarizer), "maximum error < 1e-12")
    check("polarizer_intensity_bounds", all(0 <= r["relative_intensity"] <= 1 for r in polarizer),
          [r["relative_intensity"] for r in polarizer], "each value in [0,1]")
    errors = [r["absolute_error"] for r in convergence]
    check("quadrature_error_decreases", len(errors) == len(RESOLUTIONS)
          and all(b < a for a,b in zip(errors, errors[1:])), errors,
          "strict decrease for successive grid refinement")
    order = convergence[-1]["observed_order"]
    check("quadrature_second_order", order is not None and 1.95 <= order <= 2.05,
          order, "final observed order in [1.95,2.05]")
    return {"passed": all(r["passed"] for r in checks), "checks": checks}


def run_optics():
    start = perf_counter()
    result = {"photons": photon_references(), "polarizer": polarizer_references(),
              "quadrature": midpoint_convergence()}
    return {"schema_version": 1, "experiment_id": "visible_light_references",
            "scope": "Fixed visible-light classroom optics; no source or exposure model.",
            "configuration": {"wavelengths_nm": list(WAVELENGTHS_NM),
                              "polarizer_angles_deg": list(POLARIZER_ANGLES_DEG),
                              "quadrature_subintervals": list(RESOLUTIONS)},
            "environment": {"python": platform.python_version(), "numpy": np.__version__,
                            "platform": platform.system()},
            "quantity_units": {"wavelength_nm": "nm", "frequency_thz": "THz",
                               "energy_ev": "eV", "angle_deg": "degree",
                               "relative_intensity": "1", "quadrature": "1"},
            "result": result, "validation": validate(result),
            "performance": {"workers": 1, "elapsed_seconds": perf_counter()-start}}


def write_optics_html(result, path):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go

    p, a, q = (result[k] for k in ("photons", "polarizer", "quadrature"))
    fig = make_subplots(rows=1, cols=3,
                        subplot_titles=("Visible photon energy", "Ideal polarizer",
                                        "Midpoint convergence"))
    fig.add_trace(go.Scatter(x=[r["wavelength_nm"] for r in p],
                             y=[r["energy_ev"] for r in p], mode="markers",
                             name="Calculated energy"), row=1, col=1)
    fig.add_trace(go.Scatter(x=[r["angle_deg"] for r in a],
                             y=[r["relative_intensity"] for r in a],
                             mode="lines+markers", name="Relative intensity"), row=1, col=2)
    fig.add_trace(go.Scatter(x=[r["subintervals"] for r in q],
                             y=[r["absolute_error"] for r in q],
                             mode="lines+markers", name="Absolute error"), row=1, col=3)
    fig.update_xaxes(title_text="Wavelength (nm)", row=1, col=1)
    fig.update_yaxes(title_text="Energy (eV)", row=1, col=1)
    fig.update_xaxes(title_text="Polarizer angle (degrees)", row=1, col=2)
    fig.update_yaxes(title_text="Relative intensity", row=1, col=2)
    fig.update_xaxes(title_text="Subintervals", type="log", row=1, col=3)
    fig.update_yaxes(title_text="Absolute error", type="log", row=1, col=3)
    fig.update_layout(title="Independent visible-light laboratory references")
    fig.write_html(str(Path(path)), include_plotlyjs=True, full_html=True)
