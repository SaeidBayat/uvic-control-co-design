#!/usr/bin/env python3
"""Reproduce the calculations in the sixteen Chapter 1–4 quantitative challenges.

These are numerical checks of stated teaching exercises, not physical validation.
Run with a Python environment containing NumPy and SciPy.
"""
from pathlib import Path
import json
import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.linalg import expm
from scipy.optimize import minimize, minimize_scalar

ROOT=Path(__file__).resolve().parents[1]
completed=[]

def check(section, passed):
    assert bool(passed), 'Quantitative challenge check failed: '+section
    completed.append(section)
    print('PASS quantitative challenge '+section,flush=True)

# 1.1: signed forces from Newton's law, independently of the course helper.
m,c,k,x,v,f=3.,2.,12.,.15,-.20,.60
spring,damper=-k*x,-c*v
u=-6*x-3*v
passive=(f+spring+damper)/m
controlled=(f+spring+damper+u)/m
check('1.1',np.allclose([spring,damper,u,passive,controlled],[-1.8,.4,-.3,-.8/3,-1.1/3]) and abs(u)<.4)

# 1.2: inverse coefficient matching, followed by direct command evaluation.
M,cp,wn,zeta=3.,2.,3.,.60
kp=np.array([M*wn**2-12.,M*wn**2-18.])
kd=2*zeta*M*wn-cp
commands=-kp*.10-kd*(-.05)
check('1.2',np.allclose(kp,[15.,9.]) and np.isclose(kd,8.8)
      and np.allclose(commands,[-1.06,-.46]) and abs(commands[0])>.8 and abs(commands[1])<.8)

# 1.3: compare calculus with an independently constrained optimizer.
def new_cost(z):return .06*z[0]**2+.04*z[1]**2
sol=minimize(new_cost,[4.,4.],bounds=[(.5,8.),(0.,5.)],
             constraints=[{'type':'ineq','fun':lambda z:z.sum()-8}],
             method='SLSQP',options={'ftol':1e-12})
cap=minimize(new_cost,[4.,4.],bounds=[(.5,8.),(0.,4.)],
             constraints=[{'type':'ineq','fun':lambda z:z.sum()-8}],
             method='SLSQP',options={'ftol':1e-12})
check('1.3',sol.success and cap.success and np.allclose(sol.x,[3.2,4.8],atol=2e-5)
      and np.isclose(sol.fun,1.536,atol=1e-9) and np.allclose(cap.x,[4,4],atol=2e-5)
      and np.isclose(new_cost([5,3]),1.86) and np.isclose(cap.fun,1.6,atol=1e-8))

# 1.4: test both environmental levels before selecting nominal power.
powers=np.array([160.,220.,280.]);amplitudes=np.array([.50,.62,.78])
second_amplitudes=1.2*amplitudes;second_powers=1.2**2*powers
eligible=(amplitudes<=.8)&(second_amplitudes<=.8)
selected=np.argmax(np.where(eligible,powers,-np.inf))
check('1.4',np.allclose(second_amplitudes,[.6,.744,.936])
      and np.allclose(second_powers,[230.4,316.8,403.2]) and selected==1)

# 2.1: absolute and perturbation-coordinate balances must agree.
m,k,c,g=4.,800.,6.,9.81
ze=m*g/k;z,v,u=.070,-.15,8.
a_absolute=(m*g+u-c*v-k*z)/m
a_perturb=(u-c*v-k*(z-ze))/m
check('2.1',np.isclose(ze,.04905) and np.isclose(a_absolute,-1.965)
      and np.isclose(a_absolute,a_perturb))

# 2.2: infer parameters, then reconstruct the given period and peak ratio.
m=2.5;Td=1.6;ratio=.072/.120
alpha=-np.log(ratio)/Td;wd=2*np.pi/Td;wn=np.hypot(alpha,wd)
c_est=2*m*alpha;k_est=m*wn**2
poles=np.roots([m,c_est,k_est])
reconstructed_period=2*np.pi/abs(poles[0].imag)
reconstructed_ratio=np.exp(poles[0].real*Td)
check('2.2',np.isclose(c_est,1.596330074268721) and np.isclose(k_est,38.80796916235678)
      and np.isclose(reconstructed_period,Td) and np.isclose(reconstructed_ratio,ratio)
      and np.isclose(ratio**2,.36))

# 2.3: compare manually specified Euler steps with adaptive and exact solutions.
A=np.array([[0.,1.],[-9.,-1.5]]);B=np.array([0.,.5]);y0=np.array([.1,-.2])
f=lambda t,y:A@y+B
coarse=y0+.1*f(0,y0)
half=y0+.05*f(0,y0);fine=half+.05*f(.05,half)
ye=np.array([1/18,0.]);exact=ye+expm(.1*A)@(y0-ye)
sol=solve_ivp(f,(0,.1),y0,rtol=1e-12,atol=1e-14)
check('2.3',np.allclose(coarse,[.08,-.21]) and np.allclose(fine,[.07975,-.205125])
      and np.allclose(exact,sol.y[:,-1],atol=1e-12)
      and np.all(np.abs(fine-exact)<np.abs(coarse-exact)))

# 2.4: check the derived set at all boundaries and across a dense stiffness grid.
left=2+np.sqrt(9.24);middle=8-np.sqrt(6.24);right=8+np.sqrt(6.24)
ks=np.linspace(5,12,20001)
X1=.8/np.hypot(ks-2,1);X2=.8/np.hypot(ks-8,2)
numerical=(X1<=.25)&(X2<=.25)
interval=((ks>=left)&(ks<=middle))|((ks>=right)&(ks<=12))
X6=np.array([.8/np.hypot(6-2,1),.8/np.hypot(6-8,2)])
X11=np.array([.8/np.hypot(11-2,1),.8/np.hypot(11-8,2)])
check('2.4',np.array_equal(numerical,interval) and X6[0]<.25<X6[1]
      and np.all(X11<.25) and np.allclose([left,middle,right],[5.039736830714133,5.502000800640641,10.49799919935936]))

# 3.1: root calculation checks both target boundaries and a dense gain set.
gains=np.linspace(0,14,14001)
max_real=np.array([np.max(np.roots([1,(1+gain)/2,4]).real) for gain in gains])
away=(np.abs(gains-3)>1e-9)&(np.abs(gains-9)>1e-9)
region=(gains>3)&(gains<9)
check('3.1',np.array_equal((max_real<-1)[away],region[away])
      and np.max(np.roots([1,6.5,4]).real)>-1
      and np.isclose(np.max(np.roots([1,3,4]).real),-1.5))

# 3.2: integrate actual periodic bench power rather than only substituting the mean.
b,V,w=350.,.6,1.25
T=8*2*np.pi/w;t=np.linspace(0,T,32001);velocity=V*np.cos(w*t)
force=-b*velocity
energy=trapezoid(-force*velocity,t)
check('3.2',np.isclose(np.max(abs(force)),210.) and np.isclose(energy/T,63.)
      and np.isclose(energy,2533.380315854809) and np.isclose(.82*energy,2077.3718590009435)
      and np.isclose(.5*(200/V)*V**2,60.))

# 3.3: independently optimize the lowest state-box command rating under the dynamics.
def rating(z):return .25*z[0]+.40*z[1]
def frequency(z):return np.sqrt((8+z[0])/2)
def damping_ratio(z):return (1+z[1])/(2*np.sqrt(2*(8+z[0])))
sol=minimize(rating,[5.,4.],bounds=[(0.,100.),(0.,100.)],
             constraints=[{'type':'ineq','fun':lambda z:frequency(z)-2.5},
                          {'type':'ineq','fun':lambda z:damping_ratio(z)-.4}],
             method='SLSQP',options={'ftol':1e-12,'maxiter':200})
corners=[abs(-4.5*x-3*v) for x in [-.25,.25] for v in [-.4,.4]]
check('3.3',sol.success and np.allclose(sol.x,[4.5,3.],atol=3e-5)
      and np.isclose(sol.fun,2.325,atol=1e-8) and np.isclose(max(corners),sol.fun)
      and sol.fun>1.6)

# 3.4: evaluate sampled squared quantities using independent quadrature weights.
t=np.arange(0,2.01,.5)
xs=np.array([[.3,.18,.08,.02,0],[.3,.2,.1,.03,0]])
us=np.array([[-1.2,-.3,.2,.1,0],[-.8,-.4,.1,.05,0]])
jx=np.array([trapezoid((x/.3)**2,t)/2 for x in xs])
ju=np.array([trapezoid((u/2)**2,t)/2 for u in us])
weights=np.array([.5,1,1,1,.5])*.5/2
assert np.allclose(jx,((xs/.3)**2)@weights)
switch=(jx[1]-jx[0])/(ju[0]-ju[1])
check('3.4',np.allclose(jx,[.23388888888888887,.2663888888888889])
      and np.allclose(ju,[.05375,.03078125])
      and np.argmin(jx+.05*ju)==0 and np.argmin(jx+2*ju)==1
      and np.isclose(switch,1.414965986394559)
      and np.max(abs(us[0]))>.9 and np.max(abs(us[1]))<.9)

# 4.1: minimize the actual piecewise penalty and compare with its calculus result.
for rho in [9.,99.,199.]:
    fun=lambda a:a*a+rho*max(0.,1-a)**2
    sol=minimize_scalar(fun,bounds=(0,2),method='bounded',options={'xatol':1e-13})
    assert sol.success and np.isclose(sol.x,rho/(rho+1),atol=1e-7)
    assert sol.x<1
check('4.1',np.isclose(1-199/200,.005) and 1-99/100>.005)

# 4.2: enumerate all three nested finite sets, including their infeasible pairs.
counts=[];winners=[]
for step in [1.,.5,.25]:
    p=np.arange(1,6+step/2,step);q=np.arange(0,6+step/2,step)
    P,Q=np.meshgrid(p,q)
    valid=P+Q>=6
    J=.08*P**2+.02*Q**2
    i=np.unravel_index(np.argmin(np.where(valid,J,np.inf)),J.shape)
    counts.append((P.size,int(valid.sum())))
    winners.append((P[i],Q[i],J[i]))
check('4.2',counts==[(42,27),(143,88),(525,315)]
      and np.allclose(winners,[[1,5,.58],[1,5,.58],[1.25,4.75,.57625]]))

# 4.3: map a physical requirement violation into normalized coordinates and back.
k,kp=1199.99,4799.99
shortfall=6000-(k+kp);residual=(k+kp-6000)/6000
check('4.3',np.isclose(shortfall,.02) and np.isclose(residual,-1/300000)
      and residual>=-1e-5 and shortfall>.005
      and np.isclose((.005/6000)*6000,.005) and np.isclose(6000*1e-5,.06))

# 4.4: solve the original three-variable problem independently of the reduced formula.
def purchased_cost(z):return .08*z[0]**2+.02*z[1]**2+.01*z[2]**2
sol=minimize(purchased_cost,[2.,4.,4.5],bounds=[(.2,6.),(0.,6.),(0.,6.)],
             constraints=[{'type':'ineq','fun':lambda z:z[0]+z[1]-6},
                          {'type':'ineq','fun':lambda z:z[2]-z[1]}],
             method='SLSQP',options={'ftol':1e-12,'maxiter':200})
expected=[18/11,48/11,48/11]
check('4.4',sol.success and np.allclose(sol.x,expected,atol=3e-5)
      and np.isclose(sol.fun,.7854545454545454,atol=1e-9)
      and np.isclose(purchased_cost([3,3,3]),.99)
      and np.isclose(purchased_cost([1.2,4.8,6]),.936))

# Ensure every reviewed section actually contains its problem and worked solution.
files=[p for folder in sorted(ROOT.glob('0[1-4]_*')) for p in sorted(folder.glob('*.ipynb'))]
assert len(files)==16
for path in files:
    nb=json.loads(path.read_text())
    sources=[''.join(c['source']) if isinstance(c['source'],list) else c['source']
             for c in nb['cells'] if c['cell_type']=='markdown']
    assert sum(s.startswith('## Quantitative challenge:') for s in sources)==1,path
    assert sum('Worked quantitative solution' in s for s in sources)==1,path
    assert not any(any(ord(char)<32 and char not in '\n\t' for char in s) for s in sources),path
print(f'{len(completed)} quantitative challenges independently checked; all 16 sections contain a worked solution.')
