#!/usr/bin/env python3
"""Independent calculations for the quantitative challenges in Chapters 5–8."""
from pathlib import Path
import json, csv
import numpy as np
from scipy.linalg import expm
from scipy.integrate import quad


def axis_scores(k, kd):
    m,c,kp,x0,T=1.5,0.8,3.,0.2,10.
    A=np.array([[0,1],[-(k+kp)/m,-(c+kd)/m]])
    y0=np.array([x0,0.])
    def state(t):return expm(A*t)@y0
    Ix=quad(lambda t:state(t)[0]**2,0,T,epsabs=1e-12)[0]
    Iu=quad(lambda t:(-kp*state(t)[0]-kd*state(t)[1])**2,0,T,epsabs=1e-12)[0]
    tt=np.linspace(0,T,2001)
    history=np.array([expm(A*t)@y0 for t in tt])
    peak=float(np.max(np.abs(-kp*history[:,0]-kd*history[:,1])))
    return {'Ix':Ix,'Iu':Iu,'Jx':Ix/(T*.2**2),'Ju':Iu/(T*1.5**2),'peak':peak}


def heave(M,B,C,Gamma,a,w,b):
    impedance=complex(C-M*w*w,w*(B+b))
    phasor=Gamma*a/impedance
    Z=abs(phasor);V=w*Z
    return {'Z':Z,'V':V,'phase':-np.angle(phasor),'P':.5*b*V**2,'U':b*V}


def verify():
    result={}
    # 5.1: frequency and damping constraints on a finite catalog.
    candidates=[]
    for k in [4.,8.,12.]:
        for kd in [1.,3.,5.]:
            wn=np.sqrt((k+4)/2);zeta=(1+kd)/(2*np.sqrt(2*(k+4)))
            if wn>=2.5 and zeta>=.5:candidates.append((k,kd,wn,zeta))
    assert len(candidates)==1 and candidates[0][:2]==(12.,5.)
    result['5.1']={'candidate':candidates[0]}

    # 5.2: exact matrix-exponential trajectories and independent quadrature.
    A=axis_scores(5.,2.5);B=axis_scores(9.,3.5)
    baseA=A['Jx']+.05*A['Ju'];baseB=B['Jx']+.05*B['Ju']
    crossover=(baseA-baseB)/((9/6)**2-(5/6)**2)
    assert 0<crossover<.1 and A['peak']<1.2 and B['peak']<1.2
    result['5.2']={'A':A,'B':B,'crossover':crossover}

    # 5.3: independent displacement and force-limited excitation thresholds.
    m,c,k,kp,kd,w=2.,1.,8.,4.,3.,1.5
    D=np.hypot(k+kp-m*w*w,(c+kd)*w)
    gain=np.hypot(kp,kd*w)
    Fmotion=.15*D;Fforce=.75*D/gain
    assert Fforce<Fmotion and abs(Fforce/D*gain-.75)<1e-13
    result['5.3']={'D':D,'Fmotion':Fmotion,'Fforce':Fforce,'X':Fforce/D}

    assert 4*.4>1.4 and np.isclose(1.4/4,.35)
    result['5.4']={'command_n':1.6,'maximum_initial_displacement_m':.35}

    # 6.1: critical-damping controller capability check.
    kd_critical=2*np.sqrt(3*(12+6))-2
    wn=np.sqrt(18/3);zeta_cap=12/(2*np.sqrt(54))
    k_max=12**2/(4*3)-6
    assert kd_critical>10 and zeta_cap<1 and np.isclose(k_max,6.)
    result['6.1']={'kd_critical':kd_critical,'wn':wn,'zeta_at_cap':zeta_cap,'maximum_k_for_critical':k_max}

    # 6.2: fully specified finite score/force table, independent of axis model.
    J=np.array([[.12,.09,.08],[.11,.085,.075],[.105,.088,.083]])
    U=np.array([[1.1,1.45,1.6],[1.,1.25,1.42],[1.15,1.3,1.35]])
    eligible=U<=1.4
    selected=np.unravel_index(np.argmin(np.where(eligible,J,np.inf)),J.shape)
    assert selected==(2,2) and np.isclose(J[selected],.083)
    result['6.2']={'selected':'C, gain 3','score':float(J[selected]),'baseline':.12,
                   'reduction_percent':100*(.12-.083)/.12,'feasible_count':int(eligible.sum())}

    # 6.3: infeasible inner problems must not become fake good optima.
    inner={}
    for p in [1.,2.,4.,5.]:
        allowed=[q for q in [0.,1.,2.,3.] if p+q>=6]
        inner[p]=None if not allowed else min((.08*p*p+.02*q*q,q) for q in allowed)
    assert inner[1.] is None and inner[2.] is None
    assert inner[4.]==(1.36,2.) and inner[5.]==(2.02,1.)
    result['6.3']={'inner':inner,'winner':[4.,2.,1.36]}

    # 6.4: tradeoff decomposition at a new stated preference weight.
    lam=.015
    JA=baseA+lam*(5/6)**2;JB=baseB+lam*(9/6)**2
    result['6.4']={'JA':JA,'JB':JB,'score_reduction_percent':100*(JB-JA)/JB,
                   'motion_change_percent':100*(A['Jx']-B['Jx'])/B['Jx'],
                   'effort_change_percent':100*(A['Ju']-B['Ju'])/B['Ju'],
                   'hardware_reduction_percent':100*(1-(5/9)**2)}
    assert JA<JB and A['Jx']>B['Jx']

    # 7.1: observed order, Richardson estimate, and separately given peak bound.
    coarse,middle,fine=.05120,.05030,.05024
    order=np.log2((coarse-middle)/(middle-fine))
    extrap=fine+(fine-middle)/(2**4-1)
    assert np.isclose(extrap,.050236) and 3.8<order<4.1
    result['7.1']={'order':order,'extrapolated_score':extrap,'fine_error_estimate':abs(extrap-fine),
                   'possible_force_upper_n':1.399996+8e-6}

    # 7.2: differentiate the exact harmonic formula, then check a finite change.
    m,c,k,F,w=3.,1.5,12.,2.,1.6
    delta=k-m*w*w;D2=delta**2+(c*w)**2
    sensitivity=m*w*w*delta/D2
    X0=F/np.sqrt(D2);X1=F/np.hypot(k-3.12*w*w,c*w)
    h=1e-5
    derivative=(F/np.hypot(k-(m+h)*w*w,c*w)-F/np.hypot(k-(m-h)*w*w,c*w))/(2*h)
    assert np.isclose(m*derivative/X0,sensitivity,rtol=1e-8)
    result['7.2']={'sensitivity':sensitivity,'X0':X0,'X1':X1,
                   'predicted_percent':4*sensitivity,'actual_percent':100*(X1-X0)/X0}

    # 7.3: independent calibration tests and a held-out residual.
    m=3.;k=-(m*(-.6))/.15;c=-(m*(-.2))/.3
    check=(-c*(-.15)-k*.1)/m
    assert np.isclose(k,12.) and np.isclose(c,2.) and np.isclose(check,-.3)
    result['7.3']={'k':k,'c':c,'predicted_acceleration':check,'residual':-.28-check}

    # 7.4: conservative deterministic error intervals, not confidence intervals.
    costA=(.0480-.0005,.0480+.0005);costB=(.0486-.0002,.0486+.0002)
    assert costA[1]>=costB[0]
    assert 1.392+.010>1.4 and 1.380+.006<1.4
    result['7.4']={'costA':costA,'costB':costB,'forceA_upper':1.402,'forceB_upper':1.386}

    # 8.1: transfer case, checked directly through complex impedance.
    response=heave(1500.,220.,1900.,1200.,.4,1.2,450.)
    assert response['Z']>.55 and response['phase']>np.pi/2
    result['8.1']=response

    # 8.2: resonance, motion-constrained continuum, and a quantized PTO set.
    M,B,C,Gamma,a,w=1600.,300.,2500.,1500.,.3,1.25
    F=Gamma*a; b_uncon=B;b_min=F/(w*.4)-B
    assert np.isclose(C-M*w*w,0.) and np.isclose(b_min,600.)
    Pcon=heave(M,B,C,Gamma,a,w,b_min)['P']
    discrete=[(b,heave(M,B,C,Gamma,a,w,b)) for b in [250.,500.,750.,1000.]]
    eligible=[(b,r) for b,r in discrete if r['Z']<=.4]
    b_selected,r_selected=max(eligible,key=lambda item:item[1]['P'])
    assert b_selected==750. and np.isclose(Pcon,75.)
    result['8.2']={'unconstrained_b':b_uncon,'minimum_b':b_min,'continuous_power':Pcon,
                   'discrete_b':b_selected,'discrete_power':r_selected['P'],
                   'discrete_amplitude':r_selected['Z'],
                   'quantization_loss_percent':100*(Pcon-r_selected['P'])/Pcon}

    # 8.3: independently enumerated changed scenario using the supplied CSV.
    rows=[]
    source=Path(__file__).resolve().parents[1]/'data'/'buoy_options.csv'
    with source.open(newline='') as handle:
        source_rows=list(csv.DictReader(handle))
    for row in source_rows:
        name=row['name'];M=float(row['effective_mass_kg']);B=float(row['radiation_damping_ns_m'])
        C=float(row['hydrostatic_stiffness_n_m']);Gamma=float(row['excitation_n_per_m'])
        for b in [0.,250.,500.,750.,1000.]:
            r=heave(M,B,C,Gamma,.55,1.,b)
            rows.append(dict(design=name,b=b,**r))
    feasible=[r for r in rows if r['Z']<=.75]
    winner=max(feasible,key=lambda r:r['P'])
    baseline=max([r for r in feasible if r['design']=='A'],key=lambda r:r['P'])
    assert len(feasible)==4 and (winner['design'],winner['b'])==('C',1000.)
    assert baseline['b']==750.
    capped=[r for r in feasible if r['U']<=600.]
    capped_winner=max(capped,key=lambda r:r['P'])
    assert (capped_winner['design'],capped_winner['b'])==('A',750.)
    result['8.3']={'feasible_count':len(feasible),'winner':winner,'baseline':baseline,
                   'increase_percent':100*(winner['P']-baseline['P'])/baseline['P'],
                   'feasible_rows':feasible,'force_capped_winner':capped_winner}

    # 8.4: cycle energy accounting and downstream conversion/auxiliary load.
    M,C,B,b,Z,w,eta,aux=1500.,2200.,180.,500.,.4,1.2,.85,8.
    mean_v2=(w*Z)**2/2
    Ppto=b*mean_v2;Prad=B*mean_v2;Pin=Ppto+Prad
    Pnet=eta*Ppto-aux;E_kWh=Pnet/1000
    result['8.4']={'mean_v2':mean_v2,'pto':Ppto,'radiation':Prad,'input':Pin,
                   'net':Pnet,'one_hour_kWh':E_kWh,
                   'mean_stored_energy_j':.25*M*(w*Z)**2+.25*C*Z**2}
    assert np.isclose(Ppto,57.6) and np.isclose(Pnet,40.96) and np.isclose(Pin,78.336)
    # Check the values reported in the worked solutions to their stated precision.
    def near(actual, expected, atol=6e-7):
        assert np.isclose(actual,expected,rtol=0,atol=atol),(actual,expected)
    near(result['5.1']['candidate'][2],2.828427)
    near(A['Ix'],0.01734091,6e-9);near(A['Iu'],0.15909848,6e-9)
    near(result['5.2']['B']['Ix'],0.01414341,6e-9)
    near(result['5.2']['B']['Iu'],0.39101163,6e-9)
    near(crossover,0.00480753,6e-9)
    near(result['5.3']['Fforce'],1.196439)
    near(result['6.1']['kd_critical'],12.69693846)
    near(result['6.2']['reduction_percent'],30.83333333)
    near(result['6.4']['JA'],0.05412249,6e-9)
    near(result['6.4']['JB'],0.06997744,6e-9)
    near(result['6.4']['score_reduction_percent'],22.65723047)
    near(result['7.2']['sensitivity'],1.35849057)
    near(result['7.2']['X1'],0.42773959)
    near(result['8.1']['Z'],0.568050917)
    near(result['8.1']['P'],104.54891767)
    near(result['8.1']['U'],306.74749535)
    near(result['8.2']['discrete_power'],68.87755102)
    near(result['8.3']['baseline']['P'],125.35915571)
    near(result['8.3']['winner']['P'],271.70208002)
    near(result['8.3']['increase_percent'],116.73891985)
    near(result['8.4']['mean_stored_energy_j'],174.4)
    assert len(result)==16
    return result

if __name__=='__main__':
    values=verify()
    for label,details in values.items():print('PASS',label,json.dumps(details))
    print('All 16 Chapter 5–8 quantitative challenge checks passed.')
