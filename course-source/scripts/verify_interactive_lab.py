#!/usr/bin/env python3
"""Check the actual browser model against independent ODE/matrix references.

Runs only the pure numerical script from the HTML in Node; no browser automation,
DOM access or course application mutation is involved. Requires Python's existing
NumPy/SciPy dependencies and Node.js. Writes a compact verification record.
"""
from pathlib import Path
import json
import re
import shutil
import subprocess

import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / 'assets' / 'interactives' / 'feedback-lab.html'
M, C, KP, X0, T = 2., 1., 4., .30, 12.
GRID = np.linspace(0, T, 2401)
SAMPLE_INDICES = np.array([0, 20, 100, 200, 400, 800, 1600, 2400])


def independent_response(k, kd):
    """Adaptive ODE solver, independent of the HTML's closed-form branches."""
    matrix = np.array([[0., 1.], [-(k+KP)/M, -(C+kd)/M]])
    initial = np.array([X0, 0.])
    solution = solve_ivp(lambda t, y: matrix @ y, [0, T], initial,
                         t_eval=GRID, method='DOP853', rtol=2e-12, atol=2e-14)
    assert solution.success, solution.message
    x, v = solution.y
    u = -KP*x-kd*v
    jx = float(trapezoid((x/X0)**2, GRID)/T)
    ju = float(trapezoid((u/2)**2, GRID)/T)
    # A second reference validates selected states without numerical integration.
    exponential_states = np.array([expm(matrix*t)@initial for t in GRID[SAMPLE_INDICES]])
    # Integrate quadratic scores independently using a finite-horizon Gramian.
    E = expm(matrix*T)
    def exact_average(Q):
        P = solve_continuous_lyapunov(matrix.T, -Q)
        return float(initial @ (P-E.T@P@E) @ initial/T)
    return dict(matrix=matrix, x=x, v=v, u=u, jx=jx, ju=ju,
                score=jx+.05*ju, peak=float(np.max(abs(u))),
                states=exponential_states,
                exact_jx=exact_average(np.diag([1/X0**2, 0.])),
                exact_ju=exact_average(np.outer(np.array([-KP, -kd])/2,
                                                np.array([-KP, -kd])/2)))


def run_javascript(model, cases):
    node = shutil.which('node')
    if not node:
        raise RuntimeError('Node.js is needed to verify the browser numerical model.')
    harness = r'''
const fs = require('node:fs');
const vm = require('node:vm');
const specification = JSON.parse(fs.readFileSync(0, 'utf8'));
const context = {};
vm.createContext(context);
vm.runInContext(specification.model, context);
const results = specification.cases.map(([k,kd]) => context.feedbackResponse(k,kd));
const invalid = [
  [3.5,4], [24.5,4], [8,-0.25], [8,12.25],
  [NaN,4], [8,Infinity], [Infinity,4], ['8',4], [8,'4'],
  [8,4,1], [8,4,2.5], [8,4,NaN], [8,4,Infinity]
];
const rejection = invalid.map(args => {
  try { context.feedbackResponse(...args); return false; }
  catch (error) { return error.name === 'RangeError'; }
});
process.stdout.write(JSON.stringify({results,rejection}));
'''
    result = subprocess.run([node, '-e', harness],
                            input=json.dumps({'model':model, 'cases':cases}),
                            text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


def main():
    match = re.search(r'<script\s+id=["\']feedback-model["\']\s*>(.*?)</script>',
                      HTML.read_text(), re.S)
    assert match, 'The interactive page must expose its pure feedback-model script.'
    critical_8 = 2*np.sqrt(M*(8+KP))-C
    cases = [(4.,0.), (4.,7.), (4.,7.-1e-7), (4.,7.+1e-7), (4.,12.),
             (8.,0.), (8.,4.), (8.,critical_8), (8.,critical_8-1e-9),
             (8.,critical_8+1e-9), (8.,12.), (18.,4.), (18.,6.),
             (24.,4.), (24.,6.), (24.,12.)]
    # Both edge cases round to 2.500 N but must have different eligibility states.
    boundary = brentq(lambda kd: independent_response(18.,kd)['peak']-2.5,
                      5.,6., xtol=2e-11)
    cases.extend([(18.,boundary-1e-6), (18.,boundary+1e-6)])
    actual = run_javascript(match.group(1), cases)
    assert all(actual['rejection']), 'A nonfinite/out-of-domain model input was accepted.'
    records = []
    for (k,kd), js in zip(cases, actual['results']):
        ref = independent_response(k,kd)
        states = np.column_stack([js['x'], js['v']])
        x_error = float(np.max(abs(np.asarray(js['x'])-ref['x'])))
        v_error = float(np.max(abs(np.asarray(js['v'])-ref['v'])))
        u_error = float(np.max(abs(np.asarray(js['u'])-ref['u'])))
        exp_error = float(np.max(abs(states[SAMPLE_INDICES]-ref['states'])))
        assert len(js['t'])==len(GRID) and np.max(abs(np.asarray(js['t'])-GRID))<1e-13
        assert x_error<5e-11 and v_error<5e-11 and u_error<5e-10, (k,kd,x_error,v_error,u_error)
        assert exp_error<5e-12, (k,kd,exp_error)
        assert abs(js['jx']-ref['jx'])<1e-11
        assert abs(js['ju']-ref['ju'])<1e-11
        assert abs(js['score']-ref['score'])<1e-11
        assert abs(js['peak']-ref['peak'])<5e-10
        assert js['feasible']==(ref['peak']<=2.5)
        assert abs(js['x'][0]-X0)<1e-14 and abs(js['v'][0])<1e-14
        assert abs(js['u'][0]+1.2)<1e-14
        expected_regime = 'Critically damped' if abs(kd-(2*np.sqrt(M*(k+KP))-C))<1e-12 else ('Underdamped' if kd<2*np.sqrt(M*(k+KP))-C else 'Overdamped')
        assert js['regime']==expected_regime, (k,kd,js['regime'],expected_regime)
        assert abs(js['omega']-np.sqrt((k+KP)/M))<1e-13
        assert abs(js['zeta']-(C+kd)/(2*np.sqrt(M*(k+KP))))<1e-13
        records.append({'k_n_m':k, 'kd_ns_m':kd,
            'max_x_error_m':x_error, 'max_v_error_m_s':v_error,
            'max_u_error_n':u_error, 'matrix_exponential_state_error':exp_error,
            'motion_score':js['jx'], 'effort_score':js['ju'],
            'total_score':js['score'], 'sampled_peak_force_n':js['peak'],
            'sampled_force_rating_pass':js['feasible'], 'regime':js['regime'],
            'trapezoid_motion_error_vs_exact_integral':abs(js['jx']-ref['exact_jx']),
            'trapezoid_effort_error_vs_exact_integral':abs(js['ju']-ref['exact_ju'])})
        print(f"PASS k={k:.9g}, Kd={kd:.12g}; J={js['score']:.9f}, sampled peak={js['peak']:.9f} N")
    assert actual['results'][-2]['feasible'] and not actual['results'][-1]['feasible']
    assert f"{actual['results'][-2]['peak']:.3f}"==f"{actual['results'][-1]['peak']:.3f}"=='2.500'
    report = {'passed':True, 'model_file':str(HTML.relative_to(ROOT)),
        'cases_checked':len(records), 'invalid_inputs_rejected':len(actual['rejection']),
        'references':['Independent adaptive ODE integration (DOP853)',
                      'Matrix exponential at eight times per case',
                      'Finite-horizon quadratic Gramians'],
        'critical_and_near_critical_checked':True,
        'unrounded_force_rating_checked':True,
        'max_state_error':max(max(r['max_x_error_m'],r['max_v_error_m_s']) for r in records),
        'max_force_error_n':max(r['max_u_error_n'] for r in records),
        'records':records}
    output=ROOT/'_build'/'interactive-verification.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(f"PASS {len(records)} response cases and {len(actual['rejection'])} invalid inputs; report: {output}")


if __name__=='__main__':
    main()
