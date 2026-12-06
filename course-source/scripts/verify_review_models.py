"""Additional independent reference cases raised by the critical course review."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.integrate import solve_ivp,trapezoid,cumulative_trapezoid
from scipy.linalg import expm,solve_continuous_lyapunov
from coursekit import (load_buoys,buoy_metrics,oscillator_response,oscillator_matrix,
                       axis_metrics,time_average)
report=[]
# Nonunit angular frequencies detect missing omega factors that a unit-frequency
# benchmark cannot distinguish. Coefficients remain frozen, as stated in the model.
max_power_error=0.
for d in load_buoys():
 for omega,a in [(0.8,0.35),(1.3,0.6)]:
  for b in [250.,1000.]:
   F0=d.excitation*a
   Z=F0/complex(d.stiffness-d.mass*omega**2,omega*(d.radiation+b))
   expected=buoy_metrics(d,b,wave_amplitude=a,omega=omega)
   assert np.isclose(expected['amplitude_m'],abs(Z))
   assert np.isclose(expected['phase_rad'],-np.angle(Z))
   assert np.isclose(expected['pto_force_n'],b*abs(1j*omega*Z))
   target=.5*b*abs(1j*omega*Z)**2
   assert np.isclose(expected['power_w'],target)
   assert expected['feasible']==(abs(Z)<=.8)
   period=2*np.pi/omega
   t=np.linspace(30*period,40*period,4001)
   def rhs(time,y):
    return [y[1],(F0*np.cos(omega*time)-(d.radiation+b)*y[1]-d.stiffness*y[0])/d.mass]
   sol=solve_ivp(rhs,(0,40*period),[0.,0.],t_eval=t,rtol=1e-9,atol=1e-11)
   assert sol.success
   observed=trapezoid(b*sol.y[1]**2,t)/(t[-1]-t[0])
   error=abs(observed-target)/target
   max_power_error=max(max_power_error,error)
   assert error<1e-6
report.append({'check':'Nonunit-frequency phasor and ODE comparisons','cases':12,'max_relative_power_error':float(max_power_error)})
# The true applied clipped force must enter the dynamics, not just the output.
t=np.array([0.,1e-6])
x,v,u=oscillator_response(t,kp=8,kd=3,force_limit=.8)
acc=(v[1]-v[0])/(t[1]-t[0])
assert abs(acc+1.6)<1e-5
assert u[0]==-.8
longt=np.linspace(0,10,20001)
x,v,u=oscillator_response(longt,kp=8,kd=3,force_limit=.8)
E=.5*2*v**2+.5*8*x**2
residual=E-E[0]+cumulative_trapezoid(v**2-u*v,longt,initial=0.)
assert np.max(np.abs(residual))<1e-6
report.append({'check':'Saturated dynamics and applied-force energy balance','initial_acceleration_m_s2':float(acc),'max_energy_residual_j':float(np.max(np.abs(residual)))})
# An exact finite-horizon quadratic integral from the matrix exponential and
# continuous Lyapunov equation is independent of ODE integration and quadrature.
max_score_error=0.
for k,kd in [(4.,3.),(8.,4.),(12.,2.)]:
 A=oscillator_matrix(k=k,kp=4.,kd=kd)
 x0=np.array([.3,0.]);end=expm(12*A)@x0
 U=np.outer([4.,kd],[4.,kd])
 Q=np.diag([1/(.3**2),0])+0.05*U/(2.**2)
 P=solve_continuous_lyapunov(A.T,-Q)
 exact=float((x0@P@x0-end@P@end)/12+.02*(k/8)**2)
 observed=axis_metrics(k,kd,samples=4801)['score']
 error=abs(observed-exact);max_score_error=max(max_score_error,error)
 assert error<2e-8
K,D,m,x0=8.,4.,2.,.3
Ix=x0**2*(m/(2*D)+D/(2*K));Iv=K*x0**2/(2*D)
Iu=4**2*Ix-4*3*x0**2+3**2*Iv
assert np.allclose([Ix,Iv,Iu],[.045,.09,.45])
report.append({'check':'Exact finite-horizon quadratic scores and integral identities','cases':3,'max_score_error':float(max_score_error)})
root=Path(__file__).resolve().parents[1]
(root/'_build'/'review-model-verification.json').write_text(json.dumps(report,indent=2)+'\n')
for row in report:print('PASS',row)
