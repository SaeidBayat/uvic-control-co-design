#!/usr/bin/env python3
"""Recreate explanatory course diagrams as SVG and PNG using Matplotlib."""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'_build'/'mpl-cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch
import numpy as np
OUT=ROOT/'assets'/'diagrams'
OUT.mkdir(parents=True,exist_ok=True)
N='#002754';B='#005493';G='#008538';Y='#f5aa1c';L='#eaf4fa'

def canvas(name,width=10,height=3.2):
 fig,ax=plt.subplots(figsize=(width,height),layout='constrained')
 ax.set(xlim=(0,10),ylim=(0,4));ax.axis('off')
 return fig,ax

def save(fig,name):
 fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',facecolor='white')
 fig.savefig(OUT/(name+'.png'),dpi=170,bbox_inches='tight',facecolor='white')
 plt.close(fig)

def arrow(ax,start,end,label=None,color=B,rad=0):
 ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=16,
                            linewidth=2,color=color,connectionstyle=f'arc3,rad={rad}'))
 if label:
  ax.text((start[0]+end[0])/2,(start[1]+end[1])/2+0.18,label,ha='center',color=N,fontsize=13)

def box(ax,x,y,w,h,label,fc=L):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08,rounding_size=.12',
                           linewidth=1.6,edgecolor=B,facecolor=fc))
 text=ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=14,color=N)
 ax.figure.canvas.draw()
 bounds=text.get_window_extent(ax.figure.canvas.get_renderer())
 shape=ax.transData.transform([(x,y),(x+w,y+h)])
 if bounds.width > shape[1,0]-shape[0,0]-8 or bounds.height > shape[1,1]-shape[0,1]-8:
  raise ValueError('A diagram label exceeds its box: '+label)

fig,ax=canvas('co-design-loop')
box(ax,.4,1.15,3.25,1.6,'Physical design\nmass · stiffness · geometry')
box(ax,6.35,1.15,3.25,1.6,'Feedback design\ngains · PTO damping')
arrow(ax,(3.75,2.7),(6.25,2.7),rad=-.32)
arrow(ax,(6.25,1.25),(3.75,1.25),rad=-.32,color=G)
ax.text(5,3.4,'Hardware changes the control problem',ha='center',color=N,fontsize=13)
ax.text(5,.35,'Controlled response changes the preferred hardware',ha='center',color=N,fontsize=13)
save(fig,'co-design-loop')

fig,ax=canvas('oscillator')
ax.plot([.9,.9],[.65,3.4],color=N,lw=3)
for y in np.arange(.7,3.4,.22):ax.plot([.6,.9],[y-.15,y],color=N,lw=1)
xs=np.linspace(1.35,4.1,15);ys=2.7+np.array([0]+[.17*(-1)**i for i in range(13)]+[0])
ax.plot([.9,1.35],[2.7,2.7],color=N,lw=1.8);ax.plot(xs,ys,color=B,lw=1.8)
ax.plot([4.1,4.6],[2.7,2.7],color=N,lw=1.8)
ax.add_patch(Rectangle((4.6,1.55),1.5,1.6,facecolor=L,edgecolor=B,lw=2))
ax.text(5.35,2.35,'m',ha='center',color=N,fontsize=18)
ax.text(2.8,3.1,'Spring k',ha='center',color=N,fontsize=13)
ax.plot([.9,2.2],[1.8,1.8],color=N,lw=1.8)
ax.plot([2.2,2.2,3.2],[1.55,2.05,2.05],color=N,lw=1.8)
ax.plot([2.2,3.2],[1.55,1.55],color=N,lw=1.8)
ax.plot([2.85,2.85],[1.6,2.0],color=N,lw=2)
ax.plot([2.85,4.6],[1.8,1.8],color=N,lw=1.8)
ax.text(2.8,1.0,'Damper c',ha='center',color=N,fontsize=13)
arrow(ax,(6.12,2.35),(8.5,2.35),'Applied force u + f',color=G)
arrow(ax,(4.6,3.65),(6.6,3.65),'Positive x')
ax.text(5,.3,'Displacement measured from equilibrium · fixed support',ha='center',fontsize=14,color=N)
save(fig,'oscillator')

fig,ax=canvas('feedback')
box(ax,.35,1.25,2.8,1.4,'Controller\nu = −Kp x − Kd v')
box(ax,4.6,1.25,2.25,1.4,'Mechanical plant\nm, c, k')
arrow(ax,(3.25,1.95),(4.5,1.95),'u(t)')
arrow(ax,(6.95,1.95),(9.4,1.95),'x(t), v(t)')
arrow(ax,(5.7,3.75),(5.7,2.75))
ax.text(6.9,3.45,'External force f(t)',ha='center',color=N,fontsize=13)
ax.plot([8.25,8.25,1.75],[1.95,.45,.45],color=G,lw=2)
arrow(ax,(1.75,.45),(1.75,1.15),color=G)
ax.text(5,.05,'Measured position and velocity (ideal sensing in the first model)',ha='center',fontsize=13,color=N)
save(fig,'feedback')

fig,ax=canvas('buoy-model',10,4)
wave_x=np.linspace(.2,9.8,500)
ax.plot(wave_x,2.65+.07*np.sin(5*wave_x),color=B,lw=1.6)
ax.fill_between(wave_x,0.7,2.65+.07*np.sin(5*wave_x),color=L,zorder=-1)
ax.add_patch(Rectangle((4.,2.2),1.6,1.0,facecolor=Y,edgecolor=N,lw=1.8))
ax.text(4.8,2.8,'Buoy',ha='center',fontsize=14,color=N)
ax.plot([4.8,4.8],[2.2,1.8],color=N,lw=2)
box(ax,4.45,1.05,.7,.7,'b',fc='white')
ax.plot([4.8,4.8],[1.05,.4],color=N,lw=2)
ax.plot([3.9,5.7],[.4,.4],color=N,lw=2)
for x in np.arange(3.9,5.7,.2):ax.plot([x-.1,x+.1],[.2,.4],color=N,lw=1)
ax.text(7.5,.4,'Ideal fixed PTO reference',ha='center',fontsize=13,color=N)
ax.text(7.45,1.4,r'PTO force: $-b\dot z$',ha='center',fontsize=14,color=N)
arrow(ax,(3.2,2.3),(3.2,3.65))
ax.text(2.95,3.35,r'Positive heave $z$',ha='right',fontsize=14,color=N)
arrow(ax,(4.8,3.25),(4.8,3.95),color=G)
ax.text(7,3.7,r'Excitation force $F_{\mathrm{exc}}(t)$',ha='center',fontsize=14,color=N)
ax.text(1.8,1.65,'Incident wave\namplitude a\nfrequency ω',ha='center',fontsize=14,color=N)
ax.text(7.6,2.1,'Restoring: $-Cz$\nRadiation: $-B\\dot z$',
        ha='center',va='center',linespacing=1.4,fontsize=13,color=N)
save(fig,'buoy-model')

fig,ax=canvas('workflow',10,2.7)
labels=['Choose\nhardware + gains','Predict\nresponse','Check\nconstraints','Compare\nfeasible choices']
for i,label in enumerate(labels):
 x=.15+i*2.55
 box(ax,x,1.1,2.05,1.7,label)
 if i<3:arrow(ax,(x+2.12,1.95),(x+2.47,1.95))
ax.text(5,.3,'Shared model · scenario · objective · numerical settings',ha='center',fontsize=14,color=N)
save(fig,'workflow')
print('Created five scientific diagrams in SVG and PNG.')
