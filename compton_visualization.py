#!/usr/bin/env python3
"""Standalone textbook Compton scattering of a 100 keV X-ray in a lab.

One free electron initially at rest. No atmosphere, geographic coordinates,
source modelling, radiation transport, or collective fields are represented.
"""
import argparse
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

E0 = 100.0  # incident photon energy, keV
REST = 510.99895  # electron rest energy, keV


def collision(angle_deg):
    """Return photon energy, electron kinetic energy, and momenta times c (keV)."""
    theta = np.deg2rad(angle_deg)
    scattered = E0 / (1 + E0 / REST * (1 - np.cos(theta)))
    photon = scattered * np.array([np.cos(theta), np.sin(theta)])
    electron = np.array([E0, 0.0]) - photon
    # Stable relativistic kinetic energy from momentum, with c absorbed in units.
    pc2 = float(electron @ electron)
    kinetic = pc2 / (np.sqrt(REST**2 + pc2) + REST)
    return scattered, kinetic, photon, electron


def self_test():
    for angle in np.linspace(0, 180, 181):
        scattered, kinetic, photon, electron = collision(angle)
        np.testing.assert_allclose(scattered + kinetic, E0, atol=1e-10)
        np.testing.assert_allclose(photon + electron, [E0, 0], atol=1e-10)
        np.testing.assert_allclose(np.linalg.norm(photon), scattered, atol=1e-10)
        assert kinetic >= 0 and scattered > 0
    np.testing.assert_allclose(collision(0)[:2], [E0, 0], atol=1e-10)
    np.testing.assert_allclose(collision(180)[0], E0 / (1 + 2 * E0 / REST))
    print('PASS: energy, vector momentum, and limiting cases (181 angles).')


def traces(angle):
    scattered, kinetic, photon, electron = collision(angle)
    def vector(v, name, color):
        x, y = v / E0
        return go.Scatter(x=[0, x], y=[0, y], mode='lines+markers',
                          line=dict(color=color, width=4),
                          marker=dict(size=[0, 12], symbol=['circle', 'circle']),
                          name=name, hovertemplate=name+'<extra></extra>')
    return [vector(photon, 'Scattered photon', '#fbbf24'),
            vector(electron, 'Recoil electron', '#22d3ee'),
            go.Bar(x=['Scattered photon', 'Electron kinetic'], y=[scattered, kinetic],
                   marker_color=['#fbbf24', '#22d3ee'], text=[f'{scattered:.2f}', f'{kinetic:.2f}'],
                   textposition='outside', showlegend=False, hovertemplate='%{y:.3f} keV<extra></extra>')]


def build():
    fig = make_subplots(rows=1, cols=2, column_widths=[.6,.4],
                        subplot_titles=['Momentum diagram (normalized)', 'Outgoing energies (keV)'])
    fig.add_trace(go.Scatter(x=[-1, 0], y=[0, 0], mode='lines+markers',
                             line=dict(color='#e2e8f0', width=3, dash='dash'),
                             marker=dict(size=[0, 7]), name='Incoming X-ray'), row=1,col=1)
    angle0 = 90
    for i, trace in enumerate(traces(angle0)):
        fig.add_trace(trace, row=1, col=1 if i < 2 else 2)
    frames = []
    for angle in range(0,181,5):
        frames.append(go.Frame(name=str(angle), data=traces(angle), traces=[1,2,3]))
    fig.frames = frames
    steps = [dict(method='animate', label=str(a), args=[[str(a)],
                 dict(mode='immediate', frame=dict(duration=0, redraw=True), transition=dict(duration=0))])
             for a in range(0,181,5)]
    fig.update_xaxes(range=[-1.15, 2.0], title_text='pₓ / pᵢ', row=1,col=1)
    fig.update_yaxes(range=[-1.12,1.12], scaleanchor='x', scaleratio=1, title_text='pᵧ / pᵢ', row=1,col=1)
    fig.update_yaxes(range=[0,120], title_text='Energy (keV)', row=1,col=2)
    fig.update_layout(template='plotly_dark', title=dict(text='Compton scattering | Single laboratory X-ray collision', x=.03),
                      height=620, margin=dict(t=100,b=140,l=65,r=35),
                      legend=dict(orientation='h', y=-.13),
                      sliders=[dict(active=angle0//5, currentvalue=dict(prefix='Photon scattering angle: ', suffix='°'),
                                    pad=dict(t=50), steps=steps)])
    fig.add_annotation(text='Vector lengths show momentum, not travel distance. Electron rest energy is excluded from the energy bars.',
                       x=.5,y=-.29,xref='paper',yref='paper',showarrow=False,font=dict(size=11))
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--output', type=Path, default=Path('compton_visualization.html'))
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        build().write_html(args.output, include_plotlyjs=True, full_html=True, auto_play=False)
        print(f'Wrote {args.output}')


if __name__ == '__main__':
    main()
