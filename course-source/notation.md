# Notation and Model Conventions

Use SI units throughout. A letter's meaning follows the stated model; the allocation example's dimensionless decisions are not dimensional spring constants.

## Mechanical axis

| Symbol | Meaning | Unit |
|---|---|---|
| $x$, $v=\dot x$ | Displacement from equilibrium and velocity | m, m/s |
| $m$ | Physical mass | kg |
| $c$ | Passive viscous damping coefficient | N s/m |
| $k$ | Passive spring stiffness | N/m |
| $f(t)$ | Prescribed external force | N |
| $u(t)$ | Actuator force applied to the plant | N |
| $K_p$, $K_d$ | Proportional and derivative feedback gains | N/m, N s/m |
| $\mathbf y=[x,v]^T$ | State vector | Components have different units |
| $T$ | Stated test horizon, or a period when identified as such | s |

The model is $m\ddot x+c\dot x+kx=f+u$ with $u=-K_px-K_dv$. Positive $x$ and positive force point in the same chosen direction. Unless saturation is explicitly enabled, the actuator and sensing are ideal. The axis comparison uses a free release over 12 s with the rating used to **reject** an excessive ideal command.

## Dimensionless allocation example

$p$ and $q$ are normalized passive and active stiffness contributions. They satisfy $p+q\ge6$ with bounds stated in the lesson. The illustrative objective $0.08p^2+0.02q^2$ is dimensionless. It is a small optimization problem with an exact solution, not a measured economic model.

## Wave-energy buoy

| Symbol | Meaning | Unit |
|---|---|---|
| $z$, $\dot z$ | Heave from still-water equilibrium and heave velocity | m, m/s |
| $j$ | Discrete option A, B, or C | Label |
| $M_j$ | Effective mass including an added-mass contribution | kg |
| $B_j$ | Linear radiation damping | N s/m |
| $C_j$ | Linear restoring stiffness | N/m |
| $\Gamma_j$ | Excitation-force amplitude per incident-wave amplitude | N/m |
| $a$, $\omega$ | Incident-wave amplitude and angular frequency | m, rad/s |
| $b$ | Selected PTO damping coefficient | N s/m |
| $Z$ | Steady heave displacement amplitude | m |
| $\phi$ | Phase lag relative to the cosine excitation | rad |
| $\overline P$ | Ideal mean mechanical power absorbed by the PTO | W |

The teaching equation is

$$M_j\ddot z+(B_j+b)\dot z+C_jz=\Gamma_j a\cos(\omega t).$$

The PTO reacts against an ideal fixed reference. Its force **on the buoy** is $-b\dot z$, so positive absorbed PTO power is $b\dot z^2$. Radiation damping removes energy but is not counted as harvested PTO energy. Neither quantity is automatically net electrical output.

The coefficients in [the supplied CSV](data/buoy_options.csv) are synthetic and constant. They are not measurements, BEM results, or a physically validated buoy geometry. The 0.8 m requirement concerns sinusoidal **steady-state amplitude**. Start-up peaks and physical linearization limits are separate questions.

## Frequency, amplitude, and averages

Angular frequency and frequency in Hz obey $\omega=2\pi\nu$. A sinusoid $z=Z\cos(\omega t-\phi)$ has peak-to-peak travel $2Z$, RMS displacement $Z/\sqrt2$, and velocity amplitude $\omega Z$. Its period is $2\pi/\omega$.

For nonuniformly sampled data, compute a time-weighted average,

$$\overline q\approx\frac{1}{t_b-t_a}\operatorname{trapz}(q,t),$$

rather than treating every adaptive sample as an equal duration. Whole-period averages after transient decay avoid phase-window bias for periodic quantities.

## Constraint and optimization signs

Mathematical inequalities are usually written $g\le0$ here. SciPy's dictionary-style `ineq` interface instead expects a nonnegative residual. Convert the sign explicitly. A physical margin such as $Z_{\max}-Z$ is positive on the acceptable side.

Use full calculated values for constraint checks. Round only for display. A numerical tolerance is not an unstated engineering safety margin.
