"""Check scientific input conventions and rejection of invalid design calculations."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dataclasses import replace
import numpy as np
from coursekit import (harmonic_amplitude, buoy_metrics, load_buoys, time_average,
                       oscillator_response, oscillator_matrix, allocation_solve, best_feasible)
base=load_buoys()[0]
invalid=[
 lambda:buoy_metrics(base,np.inf),lambda:buoy_metrics(base,np.nan),
 lambda:buoy_metrics(replace(base,excitation=-1000),500),
 lambda:buoy_metrics(replace(base,mass=np.nan),500),
 lambda:buoy_metrics(base,500,omega=0),lambda:buoy_metrics(base,500,wave_amplitude=-1),
 lambda:harmonic_amplitude(2,np.nan,8,1,1),
 lambda:oscillator_response([0,1,np.nan]),lambda:oscillator_response([0,1],y0=(0,)),
 lambda:oscillator_response([0,1],force_limit=np.inf),
 lambda:oscillator_matrix(m=np.inf),lambda:allocation_solve(control_cap=-1),
 lambda:time_average([0,1,2],[0,2,1]),lambda:time_average([1,np.nan],[0,1]),
 lambda:time_average([1,2,3],[0,2]),
 lambda:best_feasible([{'feasible':True,'power_w':np.nan}]),
]
for call in invalid:
 try: call()
 except ValueError:pass
 else:raise AssertionError('Invalid input was accepted')
positive=harmonic_amplitude(2,1,8,1,1.5)
negative=harmonic_amplitude(2,1,8,-1,1.5)
assert positive>0 and positive==negative
zero=buoy_metrics(replace(base,excitation=0),500)
assert zero['amplitude_m']==0 and zero['power_w']==0 and zero['phase_rad']==0
print(f'PASS: {len(invalid)} invalid-input cases, signed-force amplitude, and zero-excitation convention.')
