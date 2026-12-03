#!/usr/bin/env python3
"""Independent, dimensionless classroom electron motion in a uniform field.

No geographic geometry, radiation transport, source model, or collective fields.
"""
import argparse
from pathlib import Path
import numpy as np
import plotly.graph_objects as go


def trajectory(t, pitch=45.0, field=1.0):
    """Unit speed and normalized negative charge, B along +z."""
    t = np.asarray(t, dtype=float)
    if not np.isfinite(pitch) or not 0 <= pitch <= 90:
        raise ValueError("pitch must be between 0 and 90 degrees")
    if not np.isfinite(field) or not 0.5 <= field <= 3:
        raise ValueError("relative field must be between 0.5 and 3")
    a = np.deg2rad(pitch)
    s, c = np.sin(a), np.cos(a)
    w = field * t
    pos = np.stack((s*np.sin(w)/field, s*(1-np.cos(w))/field, c*t), axis=-1)
    vel = np.stack((s*np.cos(w), s*np.sin(w), np.full_like(t,c)), axis=-1)
    force = np.stack((-field*vel[...,1], field*vel[...,0], np.zeros_like(t)), axis=-1)
    return pos, vel, force


def build(pitch=45.0, field=1.0):
    t = np.linspace(0, 4*np.pi, 161)
    p,v,f = trajectory(t,pitch,field)
    def line(xyz, name, color, width=4):
        return go.Scatter3d(x=xyz[:,0],y=xyz[:,1],z=xyz[:,2],mode="lines",
                            name=name,line=dict(color=color,width=width))
    def dynamic(i):
        point = p[i:i+1]
        return [
            line(p[:i+1],"Travelled path","#e9ac60",6),
            go.Scatter3d(x=point[:,0],y=point[:,1],z=point[:,2],mode="markers",
                         name="Electron",marker=dict(size=7,color="#e9ac60")),
            line(np.vstack((p[i],p[i]+0.8*v[i])),"Velocity","#22d3ee",6),
            line(np.vstack((p[i],p[i]+0.8*f[i]/field)),"Magnetic force (scaled)","#f472b6",6),
        ]
    fig = go.Figure()
    for x in [-2,0,2]:
        for y in [-2,0,2]:
            fig.add_trace(line(np.array([[x,y,0],[x,y,13]]),"Uniform B (+z)","#526c94",2))
            fig.data[-1].showlegend = x == -2 and y == -2
    fig.add_trace(line(p,"Complete path","#68778b",2))
    start=len(fig.data)
    fig.add_traces(dynamic(0))
    fig.frames=[go.Frame(name=str(i),data=dynamic(i),traces=list(range(start,start+4)))
                for i in range(len(t))]
    play=dict(mode="immediate",frame=dict(duration=45,redraw=True),transition=dict(duration=0))
    stop=dict(mode="immediate",frame=dict(duration=0,redraw=True),transition=dict(duration=0))
    fig.update_layout(
        title=f"Electron motion | classroom model | pitch {pitch:g}° · relative B {field:g}",
        template="plotly_dark",height=700,
        scene=dict(xaxis=dict(title="x",range=[-4.5,4.5]),
                   yaxis=dict(title="y",range=[-2,5.5]),
                   zaxis=dict(title="z",range=[-1,14]),
                   aspectmode="data",uirevision="fixed"),
        margin=dict(l=0,r=0,t=70,b=110),
        updatemenus=[dict(type="buttons",x=0,y=-0.06,buttons=[
            dict(label="Play",method="animate",args=[None,dict(**play,fromcurrent=True)]),
            dict(label="Pause",method="animate",args=[[None],stop]),
            dict(label="Reset",method="animate",args=[["0"],stop])])],
        sliders=[dict(active=0,x=0.25,len=0.72,y=-0.06,
                      currentvalue=dict(prefix="Normalized time: "),
                      steps=[dict(label=f"{value:.2f}",method="animate",args=[[str(i)],stop])
                             for i,value in enumerate(t)])])
    return fig


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pitch",type=float,default=45)
    parser.add_argument("--field",type=float,default=1)
    parser.add_argument("--output",type=Path,default=Path("electron_visualization.html"))
    args=parser.parse_args()
    build(args.pitch,args.field).write_html(str(args.output),include_plotlyjs=True,auto_play=False)
    print(f"Created {args.output}")


if __name__=="__main__":
    main()
