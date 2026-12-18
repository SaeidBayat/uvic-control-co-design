#!/usr/bin/env python3
"""Recreate explanatory diagrams as accessible vector SVG and 300 dpi PNG."""
from pathlib import Path
from html import escape
import os
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '_build' / 'mpl-cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch
import numpy as np
OUT = ROOT / 'assets' / 'diagrams'
OUT.mkdir(parents=True, exist_ok=True)
N, B, G, Y, L = '#002754', '#005493', '#008538', '#f5aa1c', '#eaf4fa'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 16,
                     'svg.hashsalt': 'uvic-control-co-design'})


def canvas(height=4.2):
    fig, ax = plt.subplots(figsize=(10, height))
    fig.subplots_adjust(left=.025, right=.975, bottom=.045, top=.965)
    ax.set(xlim=(0, 10), ylim=(0, 4.2))
    ax.axis('off')
    return fig, ax


def save(fig, name, title, description):
    fig.savefig(OUT / (name + '.svg'), facecolor='white', metadata={'Date': None})
    fig.savefig(OUT / (name + '.png'), dpi=300, facecolor='white')
    path = OUT / (name + '.svg')
    svg = path.read_text()
    end = svg.index('>', svg.index('<svg'))
    svg = svg[:end] + f' role="img" aria-labelledby="{name}-title {name}-desc"' + svg[end:]
    end = svg.index('>', svg.index('<svg')) + 1
    svg = (svg[:end] + f'\n <title id="{name}-title">{escape(title)}</title>'
           f'\n <desc id="{name}-desc">{escape(description)}</desc>' + svg[end:])
    ET.fromstring(svg)
    path.write_text('\n'.join(line.rstrip() for line in svg.splitlines()) + '\n')
    plt.close(fig)


def arrow(ax, start, end, color=B, rad=0, zorder=3):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>', mutation_scale=19,
                 linewidth=2.1, color=color, shrinkA=0, shrinkB=0,
                 connectionstyle=f'arc3,rad={rad}', zorder=zorder))


def box(ax, x, y, w, h, title, subtitle=None, fc=L, title_size=18, subtitle_size=15.5):
    # Exact visible boundaries make connecting rods meet the outline cleanly.
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                 boxstyle='round,pad=0,rounding_size=.13', linewidth=1.8,
                 edgecolor=B, facecolor=fc, zorder=4))
    labels = [ax.text(x+w/2, y+h*(.64 if subtitle else .5), title,
                  ha='center', va='center', fontsize=title_size,
                  fontweight='semibold' if subtitle else 'normal', color=N, zorder=5)]
    if subtitle:
        labels.append(ax.text(x+w/2, y+h*.30, subtitle, ha='center', va='center',
                      fontsize=subtitle_size, color=N, zorder=5))
    ax.figure.canvas.draw()
    shape = ax.transData.transform([(x,y), (x+w,y+h)])
    for label in labels:
        bounds = label.get_window_extent(ax.figure.canvas.get_renderer())
        if (bounds.x0 < shape[0,0]+5 or bounds.x1 > shape[1,0]-5
                or bounds.y0 < shape[0,1]+5 or bounds.y1 > shape[1,1]-5):
            raise ValueError('A diagram label exceeds its box: ' + label.get_text())


fig, ax = canvas(4.0)
box(ax, .2, 1.25, 3.55, 1.65, 'Physical design', 'mass · stiffness · geometry')
box(ax, 6.25, 1.25, 3.55, 1.65, 'Feedback design', 'gains · PTO damping')
arrow(ax, (3.75, 2.8), (6.25, 2.8), rad=-.33)
arrow(ax, (6.25, 1.35), (3.75, 1.35), color=G, rad=-.33)
ax.text(5, 3.75, 'Hardware changes the control problem', ha='center', fontsize=17, color=N)
ax.text(5, .35, 'Controlled response changes the preferred hardware', ha='center', fontsize=17, color=N)
save(fig, 'co-design-loop', 'Physical design and feedback design are coupled',
     'Hardware changes the control problem; controlled response changes the preferred hardware.')

fig, ax = canvas(4.1)
ax.plot([.8,.8], [.8,3.25], color=N, lw=2.6)
for y in np.arange(.85,3.25,.22):
    ax.plot([.55,.8], [y-.15,y], color=N, lw=1)
xs = np.linspace(1.2,4.05,15)
ys = 2.65 + np.array([0] + [.15*(-1)**i for i in range(13)] + [0])
ax.plot([.8,1.2], [2.65,2.65], color=N, lw=2)
ax.plot(xs, ys, color=B, lw=2)
ax.plot([4.05,4.55], [2.65,2.65], color=N, lw=2)
ax.add_patch(Rectangle((4.55,1.5),1.65,1.6,facecolor=L,edgecolor=B,lw=2,zorder=4))
ax.text(5.375,2.3,'$m$',ha='center',va='center',fontsize=24,color=N,zorder=5)
ax.text(2.65,3.15,'Spring $k$',ha='center',fontsize=17,color=N)
ax.plot([.8,2.05],[1.8,1.8],color=N,lw=2)
ax.plot([3.1,2.05,2.05,3.1],[1.55,1.55,2.05,2.05],color=B,lw=2)
ax.plot([2.75,2.75],[1.6,2.0],color=N,lw=2)
ax.plot([2.75,4.55],[1.8,1.8],color=N,lw=2)
ax.text(2.65,1.05,'Damper $c$',ha='center',fontsize=17,color=N)
arrow(ax,(6.2,2.3),(9.45,2.3),color=G)
ax.text(7.85,2.7,'Applied force $u+f$',ha='center',fontsize=17,color=N)
arrow(ax,(4.55,3.6),(6.65,3.6))
ax.text(5.6,3.9,'Positive $x$',ha='center',fontsize=17,color=N)
ax.text(5,.3,'Displacement from equilibrium · fixed support',ha='center',fontsize=17,color=N)
save(fig,'oscillator','Mass, spring and damper model',
     'A mass is attached to a fixed support by a spring and damper. Positive displacement and applied force point right.')

fig, ax = canvas(4.3)
box(ax,.15,1.35,3.3,1.55,'Controller',r'$u=-K_p x-K_d v$',subtitle_size=17)
box(ax,4.75,1.35,2.65,1.55,'Mechanical plant',r'$m,\ c,\ k$',title_size=16.5,subtitle_size=18)
arrow(ax,(3.45,2.125),(4.75,2.125))
ax.text(4.1,2.4,'$u(t)$',ha='center',fontsize=18,color=N)
arrow(ax,(7.4,2.125),(9.8,2.125))
ax.text(8.6,2.4,'$x(t),\ v(t)$',ha='center',fontsize=18,color=N)
arrow(ax,(6.075,3.85),(6.075,2.9))
ax.text(6.4,3.6,'External force $f(t)$',ha='left',fontsize=17,color=N)
ax.plot([8.7,8.7,1.8],[2.125,.65,.65],color=G,lw=2.1)
ax.plot(8.7,2.125,'o',color=G,ms=5)
arrow(ax,(1.8,.65),(1.8,1.35),color=G)
ax.text(5,.15,'Measured position and velocity · ideal sensing in the first model',ha='center',fontsize=16,color=N)
save(fig,'feedback','Position and velocity feedback',
     'The PD controller acts on a mechanical plant. Position and velocity are measured and fed back; an external force also enters the plant.')

fig, ax = canvas(4.8)
wave_x = np.linspace(.2,9.8,600)
wave_y = 2.6 + .055*np.sin(5*wave_x)
ax.fill_between(wave_x,.7,wave_y,color=L,zorder=0)
ax.plot(wave_x,wave_y,color=B,lw=1.8,zorder=1)
# Wave behind opaque body; rod ends at exact module boundaries, with butt caps.
ax.add_patch(Rectangle((4.1,2.15),1.6,1.05,facecolor=Y,edgecolor=N,lw=2,zorder=4))
ax.text(4.9,2.77,'Buoy',ha='center',va='center',fontsize=19,color=N,zorder=5)
ax.plot([4.9,4.9],[2.15,1.81],color=N,lw=2.1,solid_capstyle='butt',zorder=3)
ax.plot([4.9,4.9],[1.05,.4],color=N,lw=2.1,solid_capstyle='butt',zorder=3)
box(ax,4.42,1.05,.96,.76,'$b$',fc='white',title_size=23)
ax.plot([3.95,5.85],[.4,.4],color=N,lw=2)
for x in np.arange(3.95,5.86,.2):
    ax.plot([x-.13,x+.07],[.19,.4],color=N,lw=1)
ax.text(7.65,.4,'Ideal fixed PTO reference',ha='center',va='center',fontsize=16,color=N)
ax.text(7.7,1.4,r'PTO force: $-b\dot z$',ha='center',va='center',fontsize=18,color=N)
arrow(ax,(3.2,2.28),(3.2,3.65))
ax.text(2.95,3.4,r'Positive heave $z$',ha='right',va='center',fontsize=17,color=N)
arrow(ax,(4.9,3.28),(4.9,4.02),color=G)
ax.text(7.5,3.8,r'Excitation force $F_{\mathrm{exc}}(t)$',ha='center',va='center',fontsize=18,color=N)
ax.text(1.7,1.65,'Incident wave\namplitude $a$\nfrequency $\\omega$',ha='center',va='center',linespacing=1.45,fontsize=17,color=N)
ax.text(7.7,2.12,'Restoring: $-Cz$\nRadiation: $-B\\dot z$',ha='center',va='center',linespacing=1.5,fontsize=17,color=N)
save(fig,'buoy-model','Single-degree-of-freedom heaving buoy',
     'Incident waves excite a buoy in positive upward heave. Restoring, radiation and passive PTO forces oppose displacement or velocity. The PTO damper b connects to an ideal fixed reference.')

fig, ax = canvas(3.0)
labels=[('Choose','hardware + gains'),('Predict','response'),('Check','constraints'),('Compare','feasible choices')]
for i,(title,subtitle) in enumerate(labels):
    x=.05+i*2.55
    box(ax,x,1.2,2.2,1.85,title,subtitle,title_size=18,subtitle_size=14)
    if i<3:
        arrow(ax,(x+2.24,2.125),(x+2.51,2.125))
ax.text(5,.45,'Shared model · scenario · objective · numerical settings',ha='center',fontsize=17,color=N)
save(fig,'workflow','A consistent comparison workflow',
     'Choose hardware and gains, predict response, check constraints and compare feasible choices using shared model and numerical settings.')
print('Created five accessible vector diagrams and 300 dpi PNG companions.')
