# Course Outline

**University of Victoria · Mechanical Engineering BEng**  
*Fourth-year technical elective · One term · Prepared by Saeid Bayat*

## Course identity

**Control Co-Design of Mechanical Systems** connects physical design, feedback control, and engineering optimization through small computational models and guided design comparisons.

Designed for UVic Mechanical Engineering students entering their fourth-year technical electives, the course connects foundations from the existing BEng to engineering decisions in marine energy, mechatronics, and capstone design.

## Prerequisites

| UVic course | Foundation carried into this course |
|---|---|
| **MECH 380 — Automatic Control Engineering** | Feedback, stability, and dynamic response |
| **MECH 350 — Engineering Design** | Design requirements, alternatives, and engineering decisions |
| **CSC 349A — Numerical Analysis** | Numerical computation and interpretation of results |

The course builds on these foundations, using the names in [UVic's undergraduate course list](https://www.uvic.ca/ecs/mechanical/students/undergraduate-courses/index.php). Familiarity with differential equations, linear algebra, and basic MATLAB or Python programming is also expected. Optimization concepts are introduced within the course.

## Intended learning outcomes

1. Explain interactions between physical design and controller choices.
2. Simulate and check a simple mechanical-system model.
3. Formulate objectives, design variables, and engineering constraints.
4. Compare sequential and integrated choices under common conditions.
5. Evaluate feasibility, numerical reliability, and sensitivity.
6. Justify a design recommendation with reproducible evidence.

## 13-week sequence

| Week(s) | Chapter |
|---|---|
| 1 | [1. Why Design the System and Controller Together?](01_introduction/00-index.md) |
| 2–3 | [2. Modeling and Simulating Mechanical Systems](02_modeling/00-index.md) |
| 4 | [3. Feedback Control as an Engineering Design Choice](03_feedback/00-index.md) |
| 5–6 | [4. Engineering Optimization for Co-Design](04_optimization/00-index.md) |
| 7 | [5. Formulating a Control Co-Design Problem](05_formulation/00-index.md) |
| 8–9 | [6. Comparing Sequential and Integrated Design](06_design_comparisons/00-index.md) |
| 10 | [7. Checking Results and Making Engineering Decisions](07_verification/00-index.md) |
| 11–13 | [8. Guided Project: Co-Design a Wave-Energy Buoy](08_wave_energy_project/00-index.md) |

## Teaching and assessment

- Conceptual activities: identify coupling, predict trends, and interpret constraints.
- Guided notebooks: modeling, feedback, optimization, comparisons, and verification.
- Wave-energy project: a reproducible notebook, comparison plots, and a short individual explanation.
- Assessment criteria: physical reasoning, formulation, fair comparisons, feasibility checks, and communication.
- Assessment weights are given in the assessment plan below; the guided project includes a submission rubric.

## Fit within UVic's BEng

The course links control, engineering design, and numerical methods through joint hardware and controller decisions. Students can apply that workflow in **MECH 400A — Capstone Design Proposal** and **MECH 400B — Capstone Design Project**, as well as co-op work.

The [UVic curriculum connections](uvic-curriculum.md) distinguish prerequisite foundations from complementary electives and explain the fourth-year context.

## Guided buoy project outline

**UVic context:** a simplified wave-energy design study motivated by the marine renewable energy setting of Vancouver Island and [PRIMED's work](https://onlineacademiccommunity.uvic.ca/primed/). Students investigate a teaching model rather than an operational deployment.

1. Receive a simplified model, coefficients for three buoy options, five PTO damping settings, and a starting notebook.
2. Predict qualitative trends before running simulations.
3. Evaluate all fifteen combinations under the same forcing and motion limit.
4. Compare the preferred feasible combination against a fixed-buoy baseline with tuned damping.
5. Check results and justify the recommendation with power and motion plots.

Simulation is the core activity. Supplied experimental data or an available demonstration may support discussion; wave-tank access is optional.

## Optional extensions

- A second mechanical application, such as suspension or robotic motion.
- A small continuous design search after the discrete buoy comparison.
- Additional disturbance conditions or a supplied measurement dataset.

## Scope boundary

Advanced optimal-control theory, costates, pseudospectral methods, research-scale hydrodynamics, MPC implementation, and AI surrogate development are outside the required undergraduate core.

## Assessment plan

The assessment distribution connects the learning outcomes to work students can demonstrate.

| Assessment | Weight | Evidence of learning |
|---|---:|---|
| Short individual quantitative checks | 15% | Units, force balances, response calculations, and constraint interpretation |
| Guided modeling and control notebooks | 25% | Correct equations, reproducible computation, and physical explanation |
| Axis co-design comparison report | 20% | A tuned baseline, shared conditions, constraint margins, and design tradeoffs |
| Wave-energy co-design project | 30% | Predictions, the complete candidate comparison, verification, and sensitivity |
| Individual project explanation | 10% | Ability to justify assumptions, reject infeasible alternatives, and discuss limitations |

The problem bank offers choices for practice and assessment; it is not a requirement to submit every activity or problem. Each section has a quantitative challenge with a worked solution for self-checking. An instructor can select a subset for submission and use related variants for individual assessment.

## Outcome–assessment alignment

| Learning outcome | Main evidence |
|---|---|
| Explain physical–controller coupling | Inverse-gain calculations and the axis-design comparison |
| Simulate and check a mechanical model | Release-test notebook, exact-response comparison, and numerical error checks |
| Formulate objectives and constraints | Normalized allocation problems and complete design briefs |
| Compare sequential and integrated choices | Tuned baseline versus joint search under the same test contract |
| Evaluate feasibility and sensitivity | Motion/force margins, off-design cases, and independent verification |
| Justify an engineering recommendation | Project report and individual explanation |
