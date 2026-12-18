"""Small, inspectable models for the UVic undergraduate co-design course.

All dimensional quantities use SI units. Buoy coefficients are synthetic.
See data/README.md and the derivations in the notebooks for model scope.
"""
from dataclasses import dataclass
from pathlib import Path
import csv
import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent
BLUE, NAVY, GREEN, GOLD = "#005493", "#002754", "#008538", "#c77d00"


def plot_style():
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "figure.figsize": (7.4, 4.2),
            "figure.dpi": 220,
            "savefig.dpi": 300,
            "font.size": 12,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.2,
            "axes.axisbelow": True,
            "axes.prop_cycle": (
                plt.cycler(color=[BLUE, GREEN, GOLD, "#9b4d8d"])
                + plt.cycler(linestyle=["-", "--", "-.", ":"])
            ),
            "figure.constrained_layout.use": True,
        }
    )


def _finite(**values):
    """Reject nonfinite model inputs before they can contaminate a design ranking."""
    for name, value in values.items():
        if not np.all(np.isfinite(np.asarray(value, dtype=float))):
            raise ValueError(f"{name} must contain only finite numbers.")


def oscillator_matrix(m=2.0, c=1.0, k=8.0, kp=0.0, kd=0.0):
    _finite(m=m, c=c, k=k, kp=kp, kd=kd)
    if m <= 0:
        raise ValueError("Mass must be positive.")
    return np.array([[0.0, 1.0], [-(k + kp) / m, -(c + kd) / m]])


def oscillator_response(
    t,
    m=2.0,
    c=1.0,
    k=8.0,
    kp=0.0,
    kd=0.0,
    y0=(0.3, 0.0),
    force_amplitude=0.0,
    omega=1.5,
    force_limit=None,
    rtol=1e-9,
    atol=1e-11,
):
    """Integrate m*xdd + c*xd + k*x = F*cos(omega*t) + u.

    u = -kp*x - kd*xd, optionally clipped to a symmetric force limit.
    t contains output times; solve_ivp still selects its own internal steps.
    """
    _finite(
        m=m,
        c=c,
        k=k,
        kp=kp,
        kd=kd,
        y0=y0,
        force_amplitude=force_amplitude,
        omega=omega,
        rtol=rtol,
        atol=atol,
    )
    if np.shape(y0) != (2,):
        raise ValueError(
            "The initial state must contain displacement and velocity."
        )
    if c < 0 or k < 0 or omega <= 0 or rtol <= 0 or atol <= 0:
        raise ValueError(
            "Use nonnegative passive coefficients and positive frequency/tolerances."
        )
    if force_limit is not None:
        _finite(force_limit=force_limit)
    t = np.asarray(t, dtype=float)
    _finite(t=t)
    if t.ndim != 1 or len(t) < 2 or np.any(np.diff(t) <= 0):
        raise ValueError(
            "Provide at least two strictly increasing output times."
        )
    if m <= 0 or (force_limit is not None and force_limit <= 0):
        raise ValueError("Mass and any force limit must be positive.")

    def rhs(time, y):
        x, v = y
        u = -kp * x - kd * v
        if force_limit is not None:
            u = np.clip(u, -force_limit, force_limit)
        f = force_amplitude * np.cos(omega * time)
        return [v, (f + u - c * v - k * x) / m]

    sol = solve_ivp(rhs, (t[0], t[-1]), y0, t_eval=t, rtol=rtol, atol=atol)
    if not sol.success:
        raise RuntimeError(sol.message)
    x, v = sol.y
    u = -kp * x - kd * v
    if force_limit is not None:
        u = np.clip(u, -force_limit, force_limit)
    return x, v, u


def harmonic_amplitude(m, c, k, force_amplitude, omega):
    """Nonnegative steady amplitude; a negative cosine coefficient changes phase."""
    _finite(m=m, c=c, k=k, force_amplitude=force_amplitude, omega=omega)
    if m <= 0 or c <= 0 or k <= 0 or omega <= 0:
        raise ValueError(
            "Use positive mass, damping, stiffness, and frequency."
        )
    return abs(force_amplitude) / np.hypot(k - m * omega**2, c * omega)


def rk4(rhs, t, y0):
    """Classical explicit RK4 on the supplied increasing time grid."""
    t = np.asarray(t, dtype=float)
    _finite(t=t, y0=y0)
    if t.ndim != 1 or np.ndim(y0) != 1:
        raise ValueError(
            "The time grid and initial state must be one-dimensional."
        )
    if len(t) < 2 or np.any(np.diff(t) <= 0):
        raise ValueError("The integration grid must be strictly increasing.")
    y = np.empty((len(t), len(y0)), dtype=float)
    y[0] = y0
    for i, h in enumerate(np.diff(t)):
        ti, yi = t[i], y[i]
        k1 = np.asarray(rhs(ti, yi))
        k2 = np.asarray(rhs(ti + h / 2, yi + h * k1 / 2))
        k3 = np.asarray(rhs(ti + h / 2, yi + h * k2 / 2))
        k4 = np.asarray(rhs(ti + h, yi + h * k3))
        y[i + 1] = yi + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
    return y


def time_average(values, t):
    """Trapezoidal time average on a finite, strictly increasing time grid."""
    t, values = np.asarray(t), np.asarray(values)
    _finite(t=t, values=values)
    if (
        t.ndim != 1
        or values.shape != t.shape
        or len(t) < 2
        or np.any(np.diff(t) <= 0)
    ):
        raise ValueError(
            "Use matching one-dimensional values and increasing times."
        )
    return trapezoid(values, t) / (t[-1] - t[0])


def allocation_cost(z):
    """Dimensionless illustrative cost; p and q are normalized stiffness shares."""
    p, q = np.asarray(z)
    return 0.08 * p**2 + 0.02 * q**2


def allocation_solve(start=(3.0, 3.0), control_cap=6.0):
    _finite(start=start, control_cap=control_cap)
    if np.shape(start) != (2,) or control_cap < 0:
        raise ValueError(
            "Use two initial decisions and a nonnegative capability cap."
        )
    return minimize(
        allocation_cost,
        start,
        method="SLSQP",
        bounds=[(0.2, 6.0), (0.0, control_cap)],
        constraints=[{"type": "ineq", "fun": lambda z: z[0] + z[1] - 6.0}],
        options={"ftol": 1e-12, "maxiter": 200},
    )


@dataclass(frozen=True)
class Buoy:
    name: str
    mass: float
    radiation: float
    stiffness: float
    excitation: float


def load_buoys():
    with (ROOT / "data" / "buoy_options.csv").open(newline="") as f:
        return [
            Buoy(
                row["name"],
                float(row["effective_mass_kg"]),
                float(row["radiation_damping_ns_m"]),
                float(row["hydrostatic_stiffness_n_m"]),
                float(row["excitation_n_per_m"]),
            )
            for row in csv.DictReader(f)
        ]


def buoy_metrics(buoy, b, wave_amplitude=0.5, omega=1.0, motion_limit=0.8):
    """Monochromatic, constant-coefficient teaching-model response.

    Positive b opposes velocity. Power is absorbed mechanical power.
    Feasibility is based on steady-state displacement amplitude only.
    """
    _finite(
        b=b,
        omega=omega,
        wave_amplitude=wave_amplitude,
        motion_limit=motion_limit,
        mass=buoy.mass,
        radiation=buoy.radiation,
        stiffness=buoy.stiffness,
        excitation=buoy.excitation,
    )
    if buoy.excitation < 0:
        raise ValueError(
            "The excitation coefficient is a nonnegative amplitude magnitude."
        )
    if b < 0 or omega <= 0 or wave_amplitude < 0 or motion_limit <= 0:
        raise ValueError("Invalid PTO setting or wave/limit specification.")
    M, B, C = buoy.mass, buoy.radiation, buoy.stiffness
    if M <= 0 or B <= 0 or C <= 0:
        raise ValueError("Use positive teaching-model coefficients.")
    F = buoy.excitation * wave_amplitude
    delta = C - M * omega**2
    amplitude = F / np.hypot(delta, omega * (B + b))
    velocity = omega * amplitude
    phase = float(np.arctan2(omega * (B + b), delta)) if F > 0 else 0.0
    slack = motion_limit - amplitude
    return {
        "design": buoy.name,
        "b_ns_m": float(b),
        "amplitude_m": float(amplitude),
        "velocity_m_s": float(velocity),
        "power_w": float(0.5 * b * velocity**2),
        "pto_force_n": float(b * velocity),
        "phase_rad": float(phase),
        "slack_m": float(slack),
        "feasible": bool(slack >= 0.0),
    }


PTO_SETTINGS = (0.0, 250.0, 500.0, 750.0, 1000.0)


def project_grid():
    return [
        buoy_metrics(buoy, b) for buoy in load_buoys() for b in PTO_SETTINGS
    ]


def best_feasible(rows):
    candidates = [row for row in rows if row["feasible"]]
    for candidate in candidates:
        _finite(power_w=candidate["power_w"])
    if not candidates:
        raise ValueError("The tested set contains no feasible candidate.")
    return max(candidates, key=lambda row: row["power_w"])


def html_table(rows, columns):
    """Scrollable, labeled results with readable units and no fixed-layout overlap."""
    from html import escape

    labels = {
        "kd": "Gain Kd [N s/m]", "jx": "Motion score [–]",
        "ju": "Effort score [–]", "peak_n": "Peak force [N]", "pair": "Candidate",
        "design": "Buoy",
        "option": "Option",
        "b_ns_m": "PTO damping [N s/m]",
        "power_w": "Mean power [W]",
        "amplitude_m": "Amplitude [m]",
        "slack_m": "Motion margin [m]",
        "margin_m": "Motion margin [m]",
        "pto_force_n": "PTO force amplitude [N]",
        "feasible": "Feasible?",
        "k_n_m": "Spring k [N/m]",
        "kd_ns_m": "Gain Kd [N s/m]",
        "peak_force_n": "Peak force [N]",
        "motion_score": "Motion score [–]",
        "effort_score": "Effort score [–]",
        "hardware_score": "Hardware score [–]",
        "score": "Total score [–]",
        "cost": "Cost [–]",
        "J": "Cost [–]",
        "p": "p [–]",
        "q": "q [–]",
        "g_le_0": "Constraint g [–]",
        "residual": "Residual [–]",
        "iterations": "Iterations",
        "method": "Method",
        "M_kg": "M [kg]",
        "B_Ns_m": "B [N s/m]",
        "C_N_m": "C [N/m]",
        "H_N_m": "Γ [N/m]",
        "Gamma_N_m": "Γ [N/m]",
        "a_m": "Wave amplitude [m]",
        "omega_rad_s": "Angular frequency [rad/s]",
        "F0_n": "Force input [N]",
        "X_m": "Displacement amplitude [m]",
        "U_n": "Force amplitude [N]",
        "motion_margin_m": "Motion margin [m]",
        "force_margin_n": "Force margin [N]",
    }

    def fmt(value):
        if isinstance(value, (float, np.floating)):
            return f"{value:.3f}"
        return str(value)

    head = "".join(
        '<th scope="col" style="padding:10px;min-width:7rem;'
        'white-space:normal;text-align:left;border-bottom:2px solid #005493">'
        + escape(labels.get(col, col))
        + "</th>"
        for col in columns
    )
    body = ""
    for index, row in enumerate(rows):
        shade = "#f0f6fa" if index % 2 == 0 else "#ffffff"
        body += '<tr style="background:' + shade + '">'
        body += "".join(
            '<td style="padding:8px 10px;border-bottom:1px solid #d8e4ed;'
            'white-space:nowrap">' + escape(fmt(row[col])) + "</td>"
            for col in columns
        )
        body += "</tr>"
    return (
        '<div class="course-table-scroll" role="region" tabindex="0" '
        'aria-label="Calculated results; scroll horizontally on narrow screens" '
        'style="overflow-x:auto;max-width:100%"><table class="course-results" '
        'style="table-layout:auto;width:max-content;min-width:100%;border-collapse:collapse;'
        'font-family:Arial,sans-serif;font-size:14px;line-height:1.5;color:#002754;background:white">'
        "<thead><tr>"
        + head
        + "</tr></thead><tbody>"
        + body
        + "</tbody></table></div>"
    )


def axis_metrics(k, kd, samples=1201):
    """Shared finite-horizon free-response test for Chapters 5–7.

    The force limit rejects ideal PD commands; there is no saturation here.
    Sampled peak force is a numerical estimate, not a continuous-time proof.
    """
    t = np.linspace(0, 12, samples)
    x, v, u = oscillator_response(t, k=k, kp=4.0, kd=kd)
    motion = time_average((x / 0.3) ** 2, t)
    effort = time_average((u / 2.0) ** 2, t)
    hardware = 0.02 * (k / 8.0) ** 2
    peak = float(np.max(np.abs(u)))
    return {
        "k_n_m": float(k),
        "kd_ns_m": float(kd),
        "motion_score": float(motion),
        "effort_score": float(effort),
        "hardware_score": float(hardware),
        "score": float(motion + 0.05 * effort + hardware),
        "peak_force_n": peak,
        "feasible": bool(peak <= 1.4),
    }
