"""Phase 2: standalone visible-light pulse in an idealized laboratory vacuum.

Distances and time are normalized (c=1). Marker positions illustrate ray
kinematics, not measured photon counts, field strength, or radiation dose.
"""
import argparse
from pathlib import Path
import numpy as np
import plotly.graph_objects as go


def photon_positions(t):
    """A pulse of parallel rays from a fixed laboratory emitter."""
    yz = np.array([(y, z) for y in np.linspace(-0.4, 0.4, 5)
                   for z in np.linspace(-0.4, 0.4, 5)])
    return np.column_stack((np.full(len(yz), t), yz))


def markers(t):
    p = photon_positions(t)
    return go.Scatter3d(x=p[:, 0], y=p[:, 1], z=p[:, 2], mode='markers',
                        marker=dict(size=5, color='#ffce70'), name='Light pulse')


def build_figure():
    t = np.linspace(0, 3, 61)
    emitter = go.Mesh3d(x=[0]*4, y=[-.5,.5,.5,-.5], z=[-.5,-.5,.5,.5],
                        i=[0,0], j=[1,2], k=[2,3], color='#7999bb', opacity=.5,
                        name='Emitter', showlegend=True)
    fig = go.Figure(data=[emitter, markers(0)], frames=[
        go.Frame(name=str(i), data=[markers(v)], traces=[1])
        for i,v in enumerate(t)])
    args = dict(frame=dict(duration=50, redraw=True), transition=dict(duration=0),
                mode='immediate')
    fig.update_layout(title='Phase 2 · Visible-light pulse in vacuum (normalized)',
        template='plotly_dark', scene=dict(xaxis=dict(title='x (normalized)',range=[-.2,3.2]),
        yaxis=dict(title='y',range=[-.8,.8]), zaxis=dict(title='z',range=[-.8,.8]),
        aspectmode='data', uirevision='fixed'),
        updatemenus=[dict(type='buttons', x=0, y=0, buttons=[
            dict(label='Play',method='animate',args=[None,args]),
            dict(label='Pause',method='animate',args=[[None],dict(mode='immediate',frame=dict(duration=0,redraw=False),transition=dict(duration=0))])])],
        sliders=[dict(active=0,x=.15,len=.82,y=0,currentvalue=dict(prefix='Normalized time: '),
            steps=[dict(label=f'{v:.2f}',method='animate',args=[[str(i)],args]) for i,v in enumerate(t)])],
        margin=dict(l=0,r=0,t=65,b=90))
    return fig


def self_test():
    p0, p1 = photon_positions(0), photon_positions(1.5)
    assert p0.shape == (25,3)
    np.testing.assert_allclose(p1-p0, np.tile([1.5,0,0], (25,1)))
    np.testing.assert_allclose(photon_positions(0), p0)
    fig = build_figure()
    assert len(fig.frames) == 61
    assert all(tuple(frame.traces) == (1,) for frame in fig.frames)
    assert len(fig.layout.sliders[0].steps) == len(fig.frames)
    print('All phase 2 self-tests passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--output', type=Path, default=Path('photon_visualization.html'))
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        build_figure().write_html(str(args.output), include_plotlyjs=True, auto_play=False)
        print(f'Created {args.output}')
