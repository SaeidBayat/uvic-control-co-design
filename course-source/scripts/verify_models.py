#!/usr/bin/env python3
"""Independent reference checks for the teaching models, not physical validation."""
from pathlib import Path
import json, sys, platform
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import scipy
from scipy.linalg import expm
from scipy.integrate import solve_ivp, trapezoid, cumulative_trapezoid
from coursekit import (oscillator_response,oscillator_matrix,rk4,
                       allocation_solve,allocation_cost,load_buoys,
                       buoy_metrics,project_grid,best_feasible)
checks=[]

def passed(name,**evidence):
    checks.append({'check':name,'status':'passed',**evidence})
    print('PASS',name,flush=True)

# The matrix exponential is independent of the hand-written underdamped formula.
t=np.linspace(0,12,1201)
x,v,u=oscillator_response(t)
A=oscillator_matrix()
exact=np.array([expm(A*ti)@np.array([0.3,0.]) for ti in t])
err=float(np.max(np.abs(np.column_stack([x,v])-exact)))
assert err < 3e-8,err
passed('Free-response integration versus matrix exponential',max_state_error=err)

# Check a physically meaningful equivalence and its force limitation.
x1,v1,u1=oscillator_response(t,k=8.,kp=4.,kd=3.)
x2,v2,u2=oscillator_response(t,k=12.,kp=0.,kd=3.)
assert np.allclose(x1,x2,atol=1e-10) and np.allclose(v1,v2,atol=1e-10)
assert np.max(np.abs(u1-u2))>0.5
passed('Equal effective stiffness gives equal ideal motion but different actuator force')

# Energy check uses dimensional stored energy and integrated dissipation.
t_dense=np.linspace(0,12,12001)
x,v,_=oscillator_response(t_dense)
E=0.5*2*v*v+0.5*8*x*x
res=E-E[0]+cumulative_trapezoid(v*v,t_dense,initial=0.)
assert np.max(np.abs(res)) < 5e-7
passed('Passive mechanical energy balance',max_residual_j=float(np.max(np.abs(res))))

# Observe convergence on actual fixed integration grids.
errors=[]
for h in [0.2,0.1,0.05]:
    tt=np.linspace(0,10,round(10/h)+1)
    y=rk4(lambda ti,yy:A@yy,tt,[0.3,0.])
    ref=np.array([expm(A*ti)@np.array([0.3,0.]) for ti in tt])
    errors.append(float(np.max(np.abs(y-ref))))
orders=np.log2(np.array(errors[:-1])/np.array(errors[1:]))
assert np.all(orders>3.5),orders
passed('RK4 refinement against exact linear response',observed_orders=orders.tolist())

for cap in [0.,1.,3.,4.8,6.]:
    sol=allocation_solve(start=(6.,0.),control_cap=cap)
    expected_q=min(cap,4.8);expected=np.array([6-expected_q,expected_q])
    assert sol.success,sol.message
    assert np.allclose(sol.x,expected,atol=3e-5)
    assert sol.x.sum()>=6-1e-8
assert np.isclose(allocation_cost([1.2,4.8]),0.576)
passed('Constrained allocation solutions versus analytic piecewise optimum')

# All 15 candidates are checked using complex impedance, an equivalent
# representation independent of the real-valued helper implementation.
buoys=load_buoys();rows=project_grid()
assert len(rows)==15 and sum(r['feasible'] for r in rows)==6
for d in buoys:
    for b in [0.,250.,500.,750.,1000.]:
        z=(d.excitation*0.5)/complex(d.stiffness-d.mass,d.radiation+b)
        result=buoy_metrics(d,b)
        assert np.isclose(abs(z),result['amplitude_m'],rtol=1e-13)
        assert np.isclose(0.5*b*abs(1j*z)**2,result['power_w'],rtol=1e-13,atol=1e-12)
        assert np.isclose(-np.angle(z),result['phase_rad'],atol=1e-13)
        assert result['feasible']==(abs(z)<=0.8)
baseline=best_feasible([r for r in rows if r['design']=='A'])
winner=best_feasible(rows)
assert (baseline['design'],baseline['b_ns_m'])==('A',500.)
assert (winner['design'],winner['b_ns_m'])==('C',1000.)
assert not buoy_metrics(buoys[2],750.)['feasible']
assert np.isclose(winner['power_w'],224.547173566879)
passed('All fifteen candidates versus complex-impedance calculation',feasible_count=6,
       baseline=baseline,winner=winner)

# Check the analytic damping optimum and motion threshold independently.
thresholds={}
for d in buoys:
    delta=d.stiffness-d.mass
    bs=float(np.hypot(d.radiation,delta))
    P0=buoy_metrics(d,bs)['power_w']
    assert P0>=buoy_metrics(d,bs*.99)['power_w']
    assert P0>=buoy_metrics(d,bs*1.01)['power_w']
    bmin=max(0.,np.sqrt(max(0.,(d.excitation*.5/.8)**2-delta**2))-d.radiation)
    assert np.isclose(buoy_metrics(d,bmin)['amplitude_m'],.8,atol=1e-12)
    thresholds[d.name]=float(bmin)
passed('Unconstrained damping maxima and steady-motion boundaries',minimum_damping_ns_m=thresholds)

# Verify each harmonic power prediction by integrating from rest. Input,
# radiation, PTO, and stored-energy terms are checked separately.
T=2*np.pi;tt=np.linspace(30*T,40*T,4001)
power_errors=[];balance_errors=[]
for d in buoys:
    for b in [0.,250.,500.,750.,1000.]:
        F=d.excitation*.5
        def rhs(t,y):
            return [y[1],(F*np.cos(t)-(d.radiation+b)*y[1]-d.stiffness*y[0])/d.mass]
        sol=solve_ivp(rhs,(0,40*T),[0.,0.],t_eval=tt,rtol=1e-9,atol=1e-11)
        assert sol.success,sol.message
        z,v=sol.y;dt=tt[-1]-tt[0]
        P=trapezoid(b*v*v,tt)/dt
        Pr=trapezoid(d.radiation*v*v,tt)/dt
        Pi=trapezoid(F*np.cos(tt)*v,tt)/dt
        E=.5*d.mass*v*v+.5*d.stiffness*z*z
        expected=buoy_metrics(d,b)
        relative=abs(P-expected['power_w'])/max(1.,expected['power_w'])
        balance=abs(Pi-Pr-P-(E[-1]-E[0])/dt)
        power_errors.append(relative);balance_errors.append(balance)
        assert relative<4e-6,(d.name,b,relative)
        assert balance<2e-4,(d.name,b,balance)
        assert np.max(np.abs(z)) <= expected['amplitude_m']*(1+1e-5)+1e-6
passed('All fifteen harmonic powers versus independent time integration',
       maximum_relative_power_error=float(max(power_errors)),
       maximum_energy_rate_balance_residual_w=float(max(balance_errors)))

# Verify that the exact notebook files delivered to students contain executed
# code and figures/tables, with no hidden error outputs or outline stubs.
nb_count=code_count=image_count=0
for path in sorted(ROOT.glob('[0-9][0-9]_*/*.ipynb')):
    nb=json.loads(path.read_text());nb_count+=1
    for cell in nb['cells']:
        if cell['cell_type']=='code':
            code_count+=1
            assert cell['execution_count'] is not None,path
            for output in cell.get('outputs',[]):
                assert output['output_type']!='error',(path,output)
                image_count+='image/png' in output.get('data',{})
        else:
            source=cell['source'] if isinstance(cell['source'],str) else ''.join(cell['source'])
            assert 'Outline only' not in source,path
assert nb_count==32 and image_count>=25
passed('All delivered notebooks have executed cells and no error outputs',
       notebooks=nb_count,code_cells=code_count,plot_outputs=image_count)

report={'scope':'Numerical/mathematical checks of synthetic teaching models; not experimental validation',
        'versions':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
        'checks':checks}
out=ROOT/'_build'/'model-verification.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(report,indent=2)+'\n')
print(f'{len(checks)} independent checks passed; report: {out}',flush=True)
