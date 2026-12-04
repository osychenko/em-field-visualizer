#!/usr/bin/env python3
"""Normalized textbook diagrams of dipole radiation and plane-wave polarization.

Independent classroom scenes, not a source, propagation or effects model for
an atmospheric event. No physical power, distance, frequency or field units.
"""
import numpy as np
import plotly.graph_objects as go


def angular_pattern(theta):
    """Normalized nonrelativistic electric-dipole angular power pattern."""
    return np.sin(theta)**2


def dipole_surface(n_theta=81, n_phi=101):
    theta, phi = np.meshgrid(np.linspace(0, np.pi, n_theta),
                             np.linspace(0, 2*np.pi, n_phi))
    radius = angular_pattern(theta)
    return (radius*np.sin(theta)*np.cos(phi),
            radius*np.sin(theta)*np.sin(phi),
            radius*np.cos(theta), radius)


def line(xyz, name, color, width=4):
    xyz = np.asarray(xyz)
    return go.Scatter3d(x=xyz[:,0], y=xyz[:,1], z=xyz[:,2], mode="lines",
                        name=name, line=dict(color=color, width=width))


def build_dipole():
    x,y,z,p = dipole_surface()
    fig = go.Figure()
    fig.add_trace(go.Surface(x=x,y=y,z=z,surfacecolor=p,cmin=0,cmax=1,
                             colorscale="Viridis",opacity=.83,
                             colorbar=dict(title="Relative power"),
                             name="Normalized pattern",hoverinfo="skip"))
    fig.add_trace(line([[0,0,-1.15],[0,0,1.15]],"Oscillation axis (+z)","#fbbf24",5))
    # A rotating meridional outline is only a viewing aid: the underlying
    # axisymmetric power pattern is unchanged.
    theta = np.linspace(0,np.pi,181)
    radius = angular_pattern(theta)
    def section(phi):
        coords = np.column_stack((radius*np.sin(theta)*np.cos(phi),
                                  radius*np.sin(theta)*np.sin(phi),
                                  radius*np.cos(theta)))
        return line(coords,"Meridional section","#f1f5f9",6)
    fig.add_trace(section(0))
    angles = np.linspace(0,2*np.pi,37)
    fig.frames = [go.Frame(name=str(i),data=[section(a)],traces=[2])
                  for i,a in enumerate(angles)]
    stop = dict(mode="immediate",frame=dict(duration=0,redraw=True),transition=dict(duration=0))
    fig.update_layout(
        title=dict(text="Classical dipole | Relative angular power<br><sup>Fixed oscillation axis; radial distance represents normalized power, not physical range</sup>",x=.03),
        template="plotly_dark",height=680,margin=dict(l=0,r=10,t=85,b=100),
        scene=dict(xaxis=dict(range=[-1.25,1.25],title="x"),
                   yaxis=dict(range=[-1.25,1.25],title="y"),
                   zaxis=dict(range=[-1.25,1.25],title="z"),
                   aspectmode="cube",uirevision="dipole"),
        sliders=[dict(active=0,x=.12,len=.85,y=-.04,
                      currentvalue=dict(prefix="View section azimuth: ",suffix="°"),
                      steps=[dict(label=str(round(np.rad2deg(a))),method="animate",
                                  args=[[str(i)],stop]) for i,a in enumerate(angles)])])
    return fig


def wave_fields(x, phase):
    """A fixed linearly polarized plane-wave diagram, in normalized units.

    E and B are scaled independently to unit amplitude for display.
    """
    x = np.asarray(x,dtype=float)
    a = np.sin(x-phase)
    zero = np.zeros_like(a)
    electric = np.stack((zero,a,zero),axis=-1)
    magnetic = np.stack((zero,zero,a),axis=-1)
    return electric, magnetic


def build_polarization():
    x = np.linspace(0,4*np.pi,241)
    origin = np.column_stack((x,np.zeros_like(x),np.zeros_like(x)))
    def dynamic(phase):
        e,b = wave_fields(x,phase)
        return [line(origin+e,"Electric field (E)","#f87171",6),
                line(origin+b,"Magnetic field (B)","#38bdf8",6)]
    fig = go.Figure()
    fig.add_trace(line([[-.2,0,0],[4*np.pi+.2,0,0]],"Propagation axis (+x)","#94a3b8",3))
    fig.add_traces(dynamic(0))
    phases = np.linspace(0,2*np.pi,61)
    fig.frames = [go.Frame(name=str(i),data=dynamic(a),traces=[1,2])
                  for i,a in enumerate(phases)]
    play = dict(mode="immediate",frame=dict(duration=55,redraw=True),transition=dict(duration=0))
    stop = dict(mode="immediate",frame=dict(duration=0,redraw=True),transition=dict(duration=0))
    fig.update_layout(
        title=dict(text="Plane wave | Linear polarization<br><sup>Normalized field amplitudes; +x propagation, E along y, B along z</sup>",x=.03),
        template="plotly_dark",height=680,margin=dict(l=0,r=0,t=90,b=110),
        scene=dict(xaxis=dict(title="Normalized position",range=[-.3,4*np.pi+.3]),
                   yaxis=dict(title="E (normalized)",range=[-1.3,1.3]),
                   zaxis=dict(title="B (normalized)",range=[-1.3,1.3]),
                   aspectmode="manual",aspectratio=dict(x=2.8,y=1,z=1),
                   uirevision="polarization"),
        updatemenus=[dict(type="buttons",x=0,y=-.06,buttons=[
            dict(label="Play",method="animate",args=[None,dict(**play,fromcurrent=True)]),
            dict(label="Pause",method="animate",args=[[None],stop]),
            dict(label="Reset",method="animate",args=[["0"],stop])])],
        sliders=[dict(active=0,x=.25,len=.72,y=-.06,
                      currentvalue=dict(prefix="Normalized phase: "),
                      steps=[dict(label=f"{a:.2f}",method="animate",args=[[str(i)],stop])
                             for i,a in enumerate(phases)])])
    return fig
