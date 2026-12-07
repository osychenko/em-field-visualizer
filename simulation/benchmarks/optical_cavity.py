"""Fixed single-mode visible-light optical cavity, an independent classroom experiment.

The spatial mode is known analytically; only its temporal coefficient is
integrated numerically. This is not a general electromagnetic field solver.
"""
from __future__ import annotations

import math
import platform
from time import perf_counter

import numpy as np

WAVELENGTH_NM = 532.0
CAVITY_LENGTH_NM = 2 * WAVELENGTH_NM
PERIOD_FS = WAVELENGTH_NM * 1e6 / 299792458
CYCLES = 4
RESOLUTIONS = (32, 64, 128, 256)


def _integrate(steps_per_cycle):
    """Velocity Verlet for the fixed, dimensionless standing-mode oscillator."""
    h = 2 * math.pi / steps_per_cycle
    count = CYCLES * steps_per_cycle
    q = np.empty(count + 1, dtype=np.float64)
    p = np.empty_like(q)
    q[0], p[0] = 1, 0
    for i in range(count):
        half = p[i] - 0.5 * h * q[i]
        q[i + 1] = q[i] + h * half
        p[i + 1] = half - 0.5 * h * q[i + 1]
    cycles = np.arange(count + 1, dtype=np.float64) / steps_per_cycle
    exact = np.cos(2 * math.pi * cycles)
    return cycles, q, p, exact


def run_cavity():
    start = perf_counter()
    rows = []
    previous = None
    for steps in RESOLUTIONS:
        t, q, p, exact = _integrate(steps)
        error = float(np.max(np.abs(q - exact)))
        energy_error = float(np.max(np.abs(q*q + p*p - 1)))
        rows.append({"steps_per_cycle": steps, "maximum_amplitude_error": error,
                     "maximum_relative_modal_energy_error": energy_error,
                     "observed_order": math.log2(previous/error) if previous and error else None})
        previous = error

    # Store every fine temporal sample. The fixed spatial mode is reconstructed
    # only in the viewer; no general field array or source is accepted.
    spatial = np.linspace(0, CAVITY_LENGTH_NM, 161)
    mode = np.sin(2 * math.pi * spatial / WAVELENGTH_NM)
    endpoints = float(max(abs(mode[0]), abs(mode[-1])))
    errors = [r["maximum_amplitude_error"] for r in rows]
    last = rows[-1]
    checks = [
        {"name": "finite_values", "passed": bool(np.all(np.isfinite(q)) and np.all(np.isfinite(p))),
         "observed": bool(np.all(np.isfinite(q)) and np.all(np.isfinite(p))), "criterion": "all modal samples finite"},
        {"name": "mirror_nodes", "passed": endpoints < 1e-12,
         "observed": endpoints, "criterion": "fixed spatial mode vanishes at both mirrors"},
        {"name": "temporal_refinement", "passed": all(b < a for a,b in zip(errors, errors[1:])),
         "observed": errors, "criterion": "strictly decreasing maximum temporal error"},
        {"name": "second_order_accuracy", "passed": 1.95 < last["observed_order"] < 2.05,
         "observed": last["observed_order"], "criterion": "final convergence order between 1.95 and 2.05"},
        {"name": "fine_amplitude_accuracy", "passed": last["maximum_amplitude_error"] < 1e-3,
         "observed": last["maximum_amplitude_error"], "criterion": "maximum normalized amplitude error < 0.001"},
        {"name": "modal_energy_error", "passed": last["maximum_relative_modal_energy_error"] < 3e-4,
         "observed": last["maximum_relative_modal_energy_error"], "criterion": "maximum relative modal energy error < 0.0003"},
    ]
    return {"schema_version": 1, "experiment_id": "fixed_visible_optical_cavity",
            "scope": "Single known standing mode in an ideal closed optical cavity; normalized amplitudes only.",
            "configuration": {"wavelength_nm": WAVELENGTH_NM, "cavity_length_nm": CAVITY_LENGTH_NM,
                              "optical_period_fs": PERIOD_FS, "cycles": CYCLES,
                              "steps_per_cycle": list(RESOLUTIONS), "method": "velocity Verlet",
                              "assumptions": "Perfect mirrors, one fixed mode, no source, no loss, no spatial field solver."},
            "environment": {"python": platform.python_version(), "numpy": np.__version__,
                            "platform": platform.system()},
            "quantity_units": {"position_nm": "nm", "time_fs": "fs", "modal_amplitude": "1",
                               "maximum_amplitude_error": "1", "maximum_relative_modal_energy_error": "1"},
            "result": {"convergence": rows,
                       "series": {"time_fs": (t*PERIOD_FS).tolist(), "numerical": q.tolist(),
                                  "analytical": exact.tolist(), "relative_modal_energy": (q*q+p*p).tolist()}},
            "validation": {"passed": all(c["passed"] for c in checks), "checks": checks},
            "performance": {"workers": 1, "elapsed_seconds": perf_counter()-start}}


def cavity_figure(report=None):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    if report is None:
        report = run_cavity()
    data = report["result"]["series"]
    t, q, ref = (np.asarray(data[k]) for k in ("time_fs", "numerical", "analytical"))
    x = np.linspace(0, CAVITY_LENGTH_NM, 161)
    mode = np.sin(2*math.pi*x/WAVELENGTH_NM)
    fig = make_subplots(rows=2, cols=1, vertical_spacing=.22,
                        subplot_titles=("Standing optical mode between ideal mirrors",
                                        "Numerically integrated temporal coefficient"))
    fig.add_scatter(x=x, y=q[0]*mode, name="Numerical field", mode="lines",
                    line=dict(color="#7ac8e9", width=4), row=1, col=1)
    fig.add_scatter(x=x, y=ref[0]*mode, name="Exact reference", mode="lines",
                    line=dict(color="#f1bb75", dash="dash"), row=1, col=1)
    fig.add_scatter(x=t, y=q, name="Numerical coefficient", mode="lines",
                    line=dict(color="#7ac8e9"), row=2, col=1)
    fig.add_scatter(x=t, y=ref, name="Exact coefficient", mode="lines",
                    line=dict(color="#f1bb75", dash="dash"), row=2, col=1)
    fig.add_scatter(x=[t[0]], y=[q[0]], name="Current time", mode="markers",
                    marker=dict(size=10,color="#ffffff"), row=2, col=1)

    indices = range(0, len(t), 16)
    fig.frames = [go.Frame(name=str(i), traces=[0,1,4], data=[
        go.Scatter(x=x,y=q[i]*mode),
        go.Scatter(x=x,y=ref[i]*mode),
        go.Scatter(x=[t[i]],y=[q[i]])]) for i in indices]
    frame_options = dict(frame=dict(duration=70,redraw=False), transition=dict(duration=0),
                         fromcurrent=True, mode="immediate")
    fig.update_layout(
        template="plotly_dark", title="Fixed visible-light optical cavity · numerical time evolution",
        height=720, margin=dict(t=85,b=115,l=65,r=25),
        legend=dict(orientation="h",y=1.07),
        updatemenus=[dict(type="buttons", direction="left", x=0, y=-.12, xanchor="left",
                         buttons=[dict(label="Play",method="animate",args=[None,frame_options]),
                                  dict(label="Pause",method="animate",args=[[None],dict(mode="immediate",frame=dict(duration=0,redraw=False),transition=dict(duration=0))])])],
        sliders=[dict(active=0,x=.22,len=.76,y=-.12,currentvalue=dict(prefix="Time (fs): "),
                      steps=[dict(label=f"{t[i]:.3f}",method="animate",
                                  args=[[str(i)],dict(mode="immediate",frame=dict(duration=0,redraw=False),transition=dict(duration=0))])
                             for i in indices])]
    )
    fig.update_xaxes(title_text="Position in cavity (nm)",range=[0,CAVITY_LENGTH_NM],row=1,col=1)
    fig.update_yaxes(title_text="Normalized field",range=[-1.1,1.1],row=1,col=1)
    fig.update_xaxes(title_text="Time (fs)",range=[0,float(t[-1])],row=2,col=1)
    fig.update_yaxes(title_text="Normalized amplitude",range=[-1.1,1.1],row=2,col=1)
    return fig


def write_cavity_html(report, path):
    cavity_figure(report).write_html(str(path), include_plotlyjs=True, full_html=True, auto_play=False)
