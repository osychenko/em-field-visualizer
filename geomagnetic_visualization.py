"""Phase 1: idealized Earth and natural magnetic dipole geometry.
All coordinates are normalized to Earth radii. The atmosphere is a visual aid,
not a density or radiation transport model. No explosion or damage model.
"""
from pathlib import Path
import argparse
import numpy as np
import plotly.graph_objects as go


def sphere(radius=1.0, n=81):
    theta, phi = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2*np.pi, 2*n))
    return (radius*np.sin(theta)*np.cos(phi), radius*np.sin(theta)*np.sin(phi), radius*np.cos(theta))


def dipole_line(l_shell, longitude, n=160):
    """External segment of an ideal dipole field line, in normalized units."""
    if l_shell <= 1:
        raise ValueError('l_shell must exceed 1')
    theta0 = np.arcsin(1/np.sqrt(l_shell))
    theta = np.linspace(theta0, np.pi-theta0, n)
    r = l_shell*np.sin(theta)**2
    return np.column_stack((r*np.sin(theta)*np.cos(longitude), r*np.sin(theta)*np.sin(longitude), r*np.cos(theta)))


def self_check():
    for shell in (1.3, 1.8, 2.5, 3.2):
        xyz = dipole_line(shell, .7, n=161)
        radii = np.linalg.norm(xyz, axis=1)
        assert np.allclose(radii[[0,-1]], 1)
        assert np.isclose(radii.max(), shell)
        assert np.all(radii >= 1-1e-12)
        assert np.allclose(xyz[:,2], -xyz[::-1,2])
    x,y,z = sphere()
    assert np.allclose(x*x+y*y+z*z, 1)


def build_figure():
    fig=go.Figure()
    x,y,z=sphere()
    # Latitude shading, not actual geography.
    shading=np.abs(z)
    fig.add_trace(go.Surface(x=x,y=y,z=z,surfacecolor=shading, cmin=0,cmax=1,
        colorscale=[[0,'#1c658e'],[.65,'#3d9bb5'],[1,'#c7e4ea']], showscale=False,
        name='Earth', showlegend=True, hoverinfo='skip', lighting=dict(ambient=.75,diffuse=.75, specular=.1)))
    # An exaggerated, nonphysical display shell for orientation.
    x,y,z=sphere(1.09,45)
    fig.add_trace(go.Surface(x=x,y=y,z=z,surfacecolor=np.zeros_like(x),
        colorscale=[[0,'#77c3f4'],[1,'#77c3f4']],opacity=.13,showscale=False,
        name='Atmosphere (schematic)',showlegend=True,hoverinfo='skip',lighting=dict(ambient=1)))
    # Geographic graticule on the stylized globe.
    gx,gy,gz=[],[],[]
    for lat in np.deg2rad([-60,-30,0,30,60]):
        t=np.linspace(0,2*np.pi,161)
        gx.extend(1.004*np.cos(lat)*np.cos(t)); gy.extend(1.004*np.cos(lat)*np.sin(t)); gz.extend(np.full(t.shape,1.004*np.sin(lat)))
        gx.append(None);gy.append(None);gz.append(None)
    for lon in np.linspace(0,2*np.pi,12,endpoint=False):
        t=np.linspace(-np.pi/2,np.pi/2,101)
        gx.extend(1.004*np.cos(t)*np.cos(lon)); gy.extend(1.004*np.cos(t)*np.sin(lon)); gz.extend(1.004*np.sin(t))
        gx.append(None);gy.append(None);gz.append(None)
    fig.add_trace(go.Scatter3d(x=gx,y=gy,z=gz,mode='lines',line=dict(color='#8ac1d7',width=1),opacity=.65,name='Graticule',hoverinfo='skip'))
    # Group each shell into one independently togglable trace.
    for shell,color in [(1.3,'#f1bd76'),(1.8,'#e6a056'),(2.5,'#c6a7f2'),(3.2,'#91a9ef')]:
        xs,ys,zs=[],[],[]
        for lon in np.linspace(0,2*np.pi,8,endpoint=False):
            xyz=dipole_line(shell,lon)
            xs.extend(xyz[:,0]);ys.extend(xyz[:,1]);zs.extend(xyz[:,2]);xs.append(None);ys.append(None);zs.append(None)
        fig.add_trace(go.Scatter3d(x=xs,y=ys,z=zs,mode='lines',line=dict(color=color,width=3),opacity=.8,
            name=f'Dipole shell L = {shell:g}',hoverinfo='skip'))
    fig.add_trace(go.Scatter3d(x=[0,0],y=[0,0],z=[-3.35,3.35],mode='lines',line=dict(color='#d8e0ec',width=2,dash='dash'),name='Dipole axis',hoverinfo='skip'))
    fig.add_trace(go.Scatter3d(x=[0,0],y=[0,0],z=[1.11,-1.11],mode='markers+text',marker=dict(size=4,color=['#efaa78','#9bb9ef']),text=['North','South'],textposition='middle right',name='Poles',hoverinfo='skip'))
    axis=dict(visible=False,range=[-3.55,3.55],showbackground=False)
    fig.update_layout(title=dict(text='Earth & ideal magnetic dipole<br><sup>Phase 1 · normalized geometry · atmosphere exaggerated · no radiation transport</sup>',x=.03),
        template='plotly_dark', paper_bgcolor='#111b2b', plot_bgcolor='#111b2b',
        scene=dict(xaxis=axis,yaxis=axis,zaxis=axis,aspectmode='cube',bgcolor='#111b2b',camera=dict(eye=dict(x=1.45,y=1.45,z=.65))),
        legend=dict(x=.01,y=.98,bgcolor='rgba(17,27,43,.75)',font=dict(size=12)),
        margin=dict(l=5,r=5,t=85,b=15),height=800,
        uirevision='geomagnetic-phase-1')
    return fig


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('geomagnetic_visualization.html'))
    args=parser.parse_args()
    self_check()
    build_figure().write_html(str(args.output),include_plotlyjs=True,full_html=True,config={'displaylogo':False,'responsive':True,'scrollZoom':True})
    print(f'Geometry checks passed. Wrote {args.output.resolve()}')


if __name__=='__main__':
    main()
