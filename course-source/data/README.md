# Teaching data

`buoy_options.csv` contains **synthetic, illustrative coefficients**, created for this course. They are not measurements, BEM results, or a UVic/PRIMED dataset. No geometric design or hydrodynamic consistency between coefficients has been established.

The model has one heave degree of freedom and an ideal fixed PTO reference. Effective mass includes an illustrative added-mass contribution. Radiation damping, restoring stiffness, and excitation coefficient are held constant. These are a pedagogical approximation to monochromatic response near the nominal frequency, not a broadband hydrodynamic model.

Nominal incident-wave amplitude: 0.5 m (height 1.0 m). Nominal angular frequency: 1 rad/s (period 2π s). Excitation amplitude is the supplied excitation coefficient multiplied by incident-wave amplitude; the force can therefore differ across designs under the same incident wave.

PTO settings: 0, 250, 500, 750, 1000 N s/m. Steady-state heave amplitude limit: 0.8 m. The motion requirement is a **steady-state amplitude** constraint, not a guarantee about start-up or all-time motion. Power is ideal absorbed mechanical PTO power, not net electrical generation.
