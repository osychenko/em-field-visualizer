#!/usr/bin/env python3
"""Independent classroom demonstrations of quantum energy budgets.

Photoemission from an idealized metal and two-photon pair production in
the centre-of-momentum frame. No rates, cross sections, material transport,
particle propagation, atmospheric interactions or source model.
"""
import math
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

WORK_FUNCTION_EV = 2.0
ELECTRON_REST_KEV = 510.99895


def photoelectric_budget(energy_ev):
    """Energy accounting in the idealized single-photon metal experiment."""
    energy = float(energy_ev)
    if not math.isfinite(energy) or energy < 0:
        raise ValueError("Photon energy must be finite and nonnegative")
    allowed = energy >= WORK_FUNCTION_EV
    return (allowed, WORK_FUNCTION_EV if allowed else 0.0,
            energy - WORK_FUNCTION_EV if allowed else 0.0)


def pair_budget(energy_kev):
    """Conditional energy budget for two equal, counterpropagating photons.

    Each photon has energy_kev in the centre-of-momentum frame.
    Kinematic permission is not a prediction of occurrence.
    """
    energy = float(energy_kev)
    if not math.isfinite(energy) or energy < 0:
        raise ValueError("Photon energy must be finite and nonnegative")
    allowed = energy >= ELECTRON_REST_KEV
    return (allowed, 2 * ELECTRON_REST_KEV if allowed else 0.0,
            2 * (energy - ELECTRON_REST_KEV) if allowed else 0.0)


def _build(energies, default, budget, threshold, factor, unit,
           title, left_title, labels, note):
    """Two-panel energy diagram with a native Plotly frame slider."""
    energies = sorted(set(float(x) for x in energies) | {float(threshold)})
    fig = make_subplots(rows=1, cols=2, column_widths=[.52,.48],
                        subplot_titles=[left_title, "Conditional energy budget"])
    x = np.linspace(min(energies), max(energies), 251)
    fig.add_trace(go.Scatter(x=x, y=factor*np.maximum(x-threshold,0),
                            mode="lines", name="Available kinetic energy",
                            line=dict(color="#22d3ee", width=3)), row=1,col=1)
    fig.add_vline(x=threshold, line_dash="dash", line_color="#fbbf24", row=1,col=1)

    def dynamic(energy):
        allowed, cost, kinetic = budget(energy)
        incoming = energy*factor
        values = [0 if allowed else incoming, cost, kinetic]
        status = "Energetically allowed" if allowed else "Below threshold"
        return [
            go.Scatter(x=[energy],y=[kinetic],xaxis="x",yaxis="y",
                       mode="markers", marker=dict(color="#fbbf24",size=12),
                       name=status,hovertemplate="%{x:.3f}, %{y:.3f}<extra></extra>"),
            go.Bar(x=labels,y=values,xaxis="x2",yaxis="y2",
                   marker_color=["#8397ad","#fbbf24","#22d3ee"],
                   text=[f"{v:.2f}" for v in values],textposition="outside",
                   showlegend=False,hovertemplate="%{y:.3f} "+unit+"<extra></extra>"),
        ]
    for i, trace in enumerate(dynamic(default)):
        fig.add_trace(trace,row=1,col=i+1)
    names = [str(i) for i in range(len(energies))]
    fig.frames = [go.Frame(name=name,data=dynamic(e),traces=[1,2])
                  for name,e in zip(names,energies)]
    steps = [dict(method="animate",label=f"{e:.3f}".rstrip("0").rstrip("."),
                  args=[[name],dict(mode="immediate",frame=dict(duration=0,redraw=True),
                                    transition=dict(duration=0))])
             for name,e in zip(names,energies)]
    fig.update_xaxes(title_text=f"Energy per photon ({unit})",row=1,col=1)
    fig.update_yaxes(title_text=f"Kinetic energy ({unit})",
                     range=[0,1.15*factor*(max(energies)-threshold)],row=1,col=1)
    fig.update_yaxes(title_text=f"Energy ({unit})",range=[0,1.2*factor*max(energies)],row=1,col=2)
    fig.update_layout(template="plotly_dark",title=dict(text=title,x=.03),
                      height=680,margin=dict(l=65,r=30,t=100,b=155),
                      legend=dict(orientation="h",y=-.12),
                      sliders=[dict(active=energies.index(float(default)),pad=dict(t=45),
                                    currentvalue=dict(prefix="Energy per photon: ",suffix=" "+unit),
                                    steps=steps)])
    fig.add_annotation(text=note,x=.5,y=-.29,xref="paper",yref="paper",
                       showarrow=False,font=dict(size=11))
    return fig


def build_photoelectric():
    return _build([1,1.5,2,2.5,3,3.5,4,4.5,5],3,photoelectric_budget,
                  WORK_FUNCTION_EV,1,"eV","Photoelectric effect | Idealized metal",
                  "Maximum photoelectron kinetic energy",
                  ["No emission","Work function","Electron kinetic"],
                  "Illustrative work function: 2 eV. Allowed emission is not an emission probability.")


def build_pair():
    return _build([400,450,500,550,600,650,700,750,800],600,pair_budget,
                  ELECTRON_REST_KEV,2,"keV","Pair production | Two-photon classroom example",
                  "Total pair kinetic energy",
                  ["No pair","Pair rest energy","Pair kinetic"],
                  "Equal opposing photons in their centre-of-momentum frame; conditional energy accounting only.")
