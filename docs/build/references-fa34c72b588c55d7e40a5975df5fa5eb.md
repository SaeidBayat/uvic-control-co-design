# Sources and Further Reading

Background readings and numerical references for control co-design, mechanical-system modeling, and the wave-energy project.

## Control co-design background

- [Saeid Bayat's control co-design notes](https://www.saeidbayat.com/CCD_notes/) and [course materials](https://www.saeidbayat.com/courses/) provide further background on coordinated physical and controller design, shared constraints, and engineering interpretation.
- [Åström and Murray, *Feedback Systems*](https://www.cds.caltech.edu/~murray/books/AM08/pdf/fbs-print_03Aug19.pdf) provides background on dynamical modeling, state-space representations, feedback, and stability. Chapters 2–3 of this book revisit those foundations through a single mechanical oscillator.

The undergraduate core uses parameterized feedback, small grids, and elementary constrained optimization. It does not require costate methods, direct trajectory transcription, MPC design, or research-scale hydrodynamics for the required course material.

## Marine modeling context

- [WEC-Sim theory documentation](https://wec-sim.github.io/WEC-Sim/main/theory/theory.html) explains radiation, excitation, restoring, and PTO forces, and distinguishes regular-wave frequency-domain coefficients from time-domain memory effects.
- [PRIMED](https://onlineacademiccommunity.uvic.ca/primed/) provides the local marine-energy context. The course's buoy coefficients are independently constructed **synthetic teaching data**, with their limitations recorded in [the notation guide](notation.md). They are not supplied by PRIMED or inferred from its deployments.

The harmonic-response and damping-optimum expressions in Chapter 8 are derived directly from the stated one-degree-of-freedom equation. The code checks that model rather than reproducing a full WEC-Sim implementation.

## Wave-energy animations

The Chapter 8 overview includes WEC animations by [MOREnergy Lab, Politecnico di Torino](https://morenergylab.polito.it/wec/), shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The original animations retain their source credit and license. They illustrate device motions and do not validate the course’s synthetic buoy coefficients.

## Numerical implementation

- SciPy [`solve_ivp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html): adaptive ODE integration, tolerances, and requested output times.
- SciPy [`minimize`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html) and [SLSQP](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html): constrained optimization interface and termination information.
- [NumPy documentation](https://numpy.org/doc/stable/): arrays and linear algebra.
- [Matplotlib documentation](https://matplotlib.org/stable/): reproducible scientific plotting.

The dependency file and recorded execution results identify the versions used for the local checks. Numerical agreement should always be interpreted within the stated physical assumptions.

## Reproducibility and model checks

The accompanying verification script checks known oscillator solutions, energy accounting, the analytic allocation optimum, finite-search agreement, all fifteen buoy candidates, and agreement between harmonic and time-domain buoy calculations. Every section notebook is executed with errors treated as failures, and its resulting plots or tables are stored in the notebook for the local website.

These checks provide numerical and mathematical evidence for the stated teaching models. Physical validation requires independent measurements and a comparison appropriate to the intended application.
