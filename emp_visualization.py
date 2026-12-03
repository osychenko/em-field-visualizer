"""Interactive qualitative 3-D electrodynamics demonstration.

Run: python emp_visualization.py
Dependencies: numpy, plotly
Produces an offline HTML visualization next to this script.
The two panels are independent, normalized examples, not a nuclear EMP model.
"""
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BLUE = '#43a5eb'
GOLD = '#ffbf69'
RED = '#ff7885'
GRAY = '#9caec2'
BG = '#101b2c'


def line(x, y, z, color, name, width=5, showlegend=False, dash=None):
    style = dict(color=color, width=width)
    if dash:
        style['dash'] = dash
    return go.Scatter3d(x=x, y=y, z=z, mode='lines', line=style,
                        name=name, showlegend=showlegend, hoverinfo='skip')


def build_figure():
    fig = make_subplots(rows=1, cols=2, specs=[[{'type': 'scene'}, {'type': 'scene'}]],
                        subplot_titles=('1 · Charged particle in a magnetic field',
                                        '2 · A transverse electromagnetic pulse'),
                        horizontal_spacing=.06)
    # Normalized, uniform magnetic field. The helix is illustrative and not
    # connected to the electromagnetic packet shown in the second panel.
    bx, by, bz = np.meshgrid([-1.1, 0, 1.1], [-1.1, 0, 1.1], [-2.5])
    fig.add_trace(go.Cone(x=bx.ravel(), y=by.ravel(), z=bz.ravel(),
                          u=np.zeros(bx.size), v=np.zeros(bx.size), w=np.ones(bx.size),
                          anchor='tail', sizemode='absolute', sizeref=.35,
                          colorscale=[[0, BLUE], [1, BLUE]], showscale=False,
                          opacity=.85, name='Background magnetic field', hoverinfo='skip'), row=1, col=1)
    gx, gy, gz = [], [], []
    for i in [-1.1, 0, 1.1]:
        for j in [-1.1, 0, 1.1]:
            gx += [i, i, None]; gy += [j, j, None]; gz += [-2.5, 2.5, None]
    fig.add_trace(line(gx, gy, gz, BLUE, 'Background magnetic field', 2, dash='dot'), row=1, col=1)
    t = np.linspace(0, 1, 361)
    hx, hy, hz = .77*np.cos(8*np.pi*t), .77*np.sin(8*np.pi*t), -2.35+4.7*t
    fig.add_trace(line(hx, hy, hz, GOLD, 'Illustrative particle trajectory', 5), row=1, col=1)
    fig.add_trace(go.Scatter3d(x=[hx[0]], y=[hy[0]], z=[hz[0]], mode='markers',
                              marker=dict(size=7, color=GOLD, line=dict(color='white',width=1)),
                              name='Electron', showlegend=False, hoverinfo='skip'), row=1, col=1)
    # A generic plane-wave packet. E and B are plotted as normalized fields,
    # not particle paths. +x propagation, E along y, B along z.
    x = np.linspace(-5, 5, 301)
    def packet(center):
        s = x-center
        return np.exp(-s*s/1.05)*np.cos(8*s)
    def field_traces(center):
        a = packet(center)
        zeros = np.zeros_like(x)
        return [line(x, a, zeros, RED, 'Electric field E', 6),
                line(x, zeros, a, BLUE, 'Wave magnetic field B', 6)]
    fig.add_trace(line([-5, 5], [0, 0], [0, 0], GRAY, 'Propagation axis', 3), row=1, col=2)
    fig.add_trace(go.Cone(x=[4.55], y=[0], z=[0], u=[1], v=[0], w=[0],
                          sizemode='absolute', sizeref=.45, anchor='tail',
                          colorscale=[[0, GRAY], [1, GRAY]], showscale=False, hoverinfo='skip'), row=1,col=2)
    for tr in field_traces(-3.1):
        fig.add_trace(tr, row=1, col=2)
    # Only update the animated traces; field geometry, axes and camera stay fixed.
    frames = []
    for i, f in enumerate(np.linspace(0, 1, 81)):
        k = round(f*(len(t)-1))
        frames.append(go.Frame(name=str(i), traces=[3,6,7], data=[
            go.Scatter3d(x=[hx[k]], y=[hy[k]], z=[hz[k]]),
            *field_traces(-3.1+6.2*f)]))
    fig.frames = frames
    axis = dict(showbackground=False, gridcolor='#34465a', zerolinecolor='#607487',
                showticklabels=False, showspikes=False)
    camera = dict(eye=dict(x=1.6,y=1.7,z=1.1))
    fig.update_layout(
        template='plotly_dark', paper_bgcolor=BG, plot_bgcolor=BG,
        font=dict(family='Arial, sans-serif',color='#e5edf5',size=13),
        title=dict(text='Electromagnetic pulses · a 3D physics demonstration',x=.5, font=dict(size=23)),
        margin=dict(l=12,r=12,t=110,b=135), height=700, showlegend=False, uirevision='keep-camera',
        scene=dict(xaxis=dict(axis,title='x',range=[-1.6,1.6]),
                   yaxis=dict(axis,title='y',range=[-1.6,1.6]),
                   zaxis=dict(axis,title='B direction',range=[-2.7,2.7]),
                   aspectmode='manual',aspectratio=dict(x=1,y=1,z=1.55),camera=camera,bgcolor=BG),
        scene2=dict(xaxis=dict(axis,title='Propagation +x',range=[-5.3,5.3]),
                    yaxis=dict(axis,title='E (normalized)',range=[-1.2,1.2]),
                    zaxis=dict(axis,title='B (normalized)',range=[-1.2,1.2]),
                    aspectmode='manual',aspectratio=dict(x=2.3,y=1,z=1),
                    camera=dict(eye=dict(x=1.35,y=1.9,z=1.25)),bgcolor=BG),
        updatemenus=[dict(type='buttons',direction='left',x=.015,y=-.045,xanchor='left',yanchor='top',
                          bgcolor='#263950',bordercolor='#607487',showactive=False,
                          buttons=[dict(label='▶ Play',method='animate',args=[None,dict(frame=dict(duration=65,redraw=True),transition=dict(duration=0),fromcurrent=True,mode='immediate')]),
                                   dict(label='Ⅱ Pause',method='animate',args=[[None],dict(frame=dict(duration=0,redraw=False),transition=dict(duration=0),mode='immediate')])])],
        sliders=[dict(active=0,x=.23,y=-.055,len=.73,xanchor='left',yanchor='top',
                      currentvalue=dict(prefix='Animation frame: '),pad=dict(t=14,b=5),
                      steps=[dict(label=str(i),method='animate',args=[[str(i)],dict(frame=dict(duration=0,redraw=True),transition=dict(duration=0),mode='immediate')]) for i in range(len(frames))])],
        annotations=[*fig.layout.annotations,
                     dict(x=.24,y=1.01,xref='paper',yref='paper',showarrow=False,
                          text=f'<span style="color:{BLUE}">Blue: background B</span> · <span style="color:{GOLD}">Gold: electron path</span>',font=dict(size=12)),
                     dict(x=.76,y=1.01,xref='paper',yref='paper',showarrow=False,
                          text=f'<span style="color:{RED}">Red: E</span> · <span style="color:{BLUE}">Blue: wave B</span> · Grey: propagation',font=dict(size=12)),
                     dict(x=.5,y=-.25,xref='paper',yref='paper',showarrow=False,align='center',
                          text='Independent, normalized examples. The fields at right are not particle trajectories.<br>Conceptual illustration only — no explosion, exposure, or damage prediction.',font=dict(size=12,color='#b5c3d3'))])
    # Move panel titles clear of the color keys.
    for annotation in fig.layout.annotations[:2]:
        annotation.y = 1.085
        annotation.font.size = 15
    return fig


if __name__ == '__main__':
    out = Path(__file__).with_name('emp_visualization.html')
    build_figure().write_html(out, include_plotlyjs=True, full_html=True,
                             config={'responsive': True, 'displaylogo': False, 'scrollZoom': True})
    print(f'Created {out}')
