#!/usr/bin/env python3
"""Schematic natural belts and independent classroom magnetic mirror.

Illustrative geometry only: no calibrated belt boundaries, particle transport,
injection, geographic mirror points, lifetimes, or dose predictions.
"""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from geomagnetic_visualization import sphere


def schematic_ring(major, minor, height):
    """Fixed illustrative toroidal geometry, not an observed belt boundary."""
    u,v = np.meshgrid(np.linspace(0,2*np.pi,101),np.linspace(0,2*np.pi,41))
    rho = major + minor*np.cos(v)
    return rho*np.cos(u), rho*np.sin(u), height*np.sin(v)


def build_belts():
    fig = go.Figure()
    x,y,z = sphere(n=51)
    fig.add_trace(go.Surface(x=x,y=y,z=z,surfacecolor=np.abs(z),
        colorscale=[[0,"#24678c"],[1,"#add8e6"]],showscale=False,
        name="Stylized Earth",showlegend=True,hoverinfo="skip"))
    for name,color,shape in [
        ("Inner belt (schematic)","#fbbf24",(1.65,.32,.38)),
        ("Outer belt (schematic)","#f87171",(2.75,.48,.65)),
    ]:
        x,y,z = schematic_ring(*shape)
        fig.add_trace(go.Surface(x=x,y=y,z=z,surfacecolor=np.zeros_like(x),
            colorscale=[[0,color],[1,color]],showscale=False,
            opacity=.32,name=name,showlegend=True,hoverinfo="skip"))
    fig.add_trace(go.Scatter3d(x=[0,0],y=[0,0],z=[-3.5,3.5],mode="lines",
        line=dict(color="#dbeafe",dash="dash",width=3),name="Magnetic axis"))
    # Rotate only a visual equatorial reference spoke to allow examination
    # of the fixed geometry. This is not particle drift or a time axis.
    def spoke(a):
        return go.Scatter3d(x=[0,3.5*np.cos(a)],y=[0,3.5*np.sin(a)],z=[0,0],
            mode="lines",line=dict(color="#e2e8f0",width=5),
            name="Viewing reference",hoverinfo="skip")
    fig.add_trace(spoke(0))
    angles=np.linspace(0,2*np.pi,37)
    fig.frames=[go.Frame(name=str(i),data=[spoke(a)],traces=[4])
                for i,a in enumerate(angles)]
    stop=dict(mode="immediate",frame=dict(duration=0,redraw=True),transition=dict(duration=0))
    axis=dict(visible=False,range=[-3.6,3.6])
    fig.update_layout(template="plotly_dark",height=700,
        title=dict(text="Natural radiation belts | schematic geometry<br><sup>Illustrative shapes, not measured boundaries or particle densities</sup>",x=.03),
        scene=dict(xaxis=axis,yaxis=axis,zaxis=axis,aspectmode="cube",uirevision="belts"),
        margin=dict(t=90,l=0,r=0,b=100),
        sliders=[dict(active=0,x=.15,len=.82,y=-.04,
            currentvalue=dict(prefix="Viewing reference angle: ",suffix="°"),
            steps=[dict(label=str(round(np.rad2deg(a))),method="animate",
                        args=[[str(i)],stop]) for i,a in enumerate(angles)])])
    return fig


def mirror_story():
    """Fixed storyboard positions, not integrated particle trajectories."""
    return ("Centre: travelling right","Approaching stronger field",
            "Right mirror: parallel motion reverses","Returning to centre",
            "Centre: travelling left","Approaching stronger field",
            "Left mirror: parallel motion reverses","Returning to centre"), (
            0,.6,.85,.6,0,-.6,-.85,-.6)


def build_mirror():
    labels, positions=mirror_story()
    fig=make_subplots(rows=1,cols=1)
    s=np.linspace(-1,1,201)
    # A schematic converging field-line drawing, not a vector-field solver.
    for i,offset in enumerate(np.linspace(-.75,.75,9)):
        fig.add_trace(go.Scatter(x=s,y=offset*(1-.65*s*s),mode="lines",
            line=dict(color="#60a5fa",width=1.5),opacity=.6,
            name="Schematic field lines",showlegend=i==0,hoverinfo="skip"))
    def marker(i):
        return go.Scatter(x=[positions[i]],y=[0],mode="markers",
            marker=dict(size=17,color="#fbbf24"),name="Illustrative guiding centre",
            text=[labels[i]],hovertemplate="%{text}<extra></extra>")
    fig.add_trace(marker(0))
    fig.frames=[go.Frame(name=str(i),data=[marker(i)],traces=[9])
                for i in range(len(labels))]
    stop=dict(mode="immediate",frame=dict(duration=0,redraw=True),transition=dict(duration=0))
    play=dict(mode="immediate",frame=dict(duration=850,redraw=True),transition=dict(duration=0))
    fig.add_annotation(x=-.85,y=.83,text="Stronger field",showarrow=False)
    fig.add_annotation(x=.85,y=.83,text="Stronger field",showarrow=False)
    fig.add_annotation(x=0,y=.83,text="Weaker field",showarrow=False)
    fig.update_xaxes(range=[-1.1,1.1],visible=False)
    fig.update_yaxes(range=[-1,1],visible=False)
    fig.update_layout(template="plotly_dark",height=650,
        title=dict(text="Magnetic mirror | laboratory storyboard<br><sup>Qualitative guiding-centre positions; not a timed orbit or field solution</sup>",x=.03),
        margin=dict(t=90,l=30,r=30,b=150),
        legend=dict(orientation="h",y=-.12),
        updatemenus=[dict(type="buttons",x=0,y=-.05,buttons=[
            dict(label="Play steps",method="animate",args=[None,dict(**play,fromcurrent=True)]),
            dict(label="Pause",method="animate",args=[[None],stop]),
            dict(label="Reset",method="animate",args=[["0"],stop])])],
        sliders=[dict(active=0,x=.3,len=.67,y=-.05,
            currentvalue=dict(prefix="Storyboard: "),
            steps=[dict(label=str(i+1),method="animate",args=[[str(i)],stop])
                   for i in range(len(labels))])])
    fig.add_annotation(x=.5,y=-.26,xref="paper",yref="paper",showarrow=False,
        text="In a magnetic mirror, parallel motion can reverse as the perpendicular share of kinetic energy increases.")
    return fig
