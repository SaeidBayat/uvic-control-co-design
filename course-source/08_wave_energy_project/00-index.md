# Chapter 8: Guided Project: Co-Design a Wave-Energy Buoy

*Weeks 11–13*

## UVic connection

Use a simplified wave-energy buoy study motivated by Vancouver Island and UVic's marine-energy setting. The project supplies synthetic teaching coefficients, a heave model, executable Python, and a shared motion limit so that every design comparison uses the same test conditions.

## Watch how wave-energy converters move

Watch which parts move relative to one another. A device's motion alone does not tell us how much power its PTO absorbs.

::::::{admonition} Show or hide WEC animations
:class: dropdown note

:::::{grid} 1 1 3 3
:class: wec-gallery

::::{grid-item}
:::{figure} ../assets/animations/heaving-point-absorber.gif
:alt: Animated notional point absorber with a yellow surface buoy moving against a seabed-connected reaction system.
:width: 100%
:class: wec-concept

**Heaving point absorber**\
The buoy moves against a seabed-connected reaction system. The PTO extracts energy from their relative motion.
:::
::::

::::{grid-item}
:::{figure} ../assets/animations/two-body-point-absorber.gif
:alt: Animated floating two-body point absorber with a yellow surface float moving relative to a submerged spar and reaction plate.
:width: 100%
:class: wec-concept

**Floating two-body absorber**\
The surface float moves relative to a submerged spar. Both bodies float, so the PTO uses their relative velocity.
:::
::::

::::{grid-item}
:::{figure} ../assets/animations/surface-attenuator.gif
:alt: Animated surface attenuator with connected floating sections rotating relative to one another as waves pass.
:width: 100%
:class: wec-concept

**Surface attenuator**\
Connected floating sections bend at their joints as waves pass. The PTO resists this relative rotation.
:::
::::
:::::
::::::

Animations: *Wave Energy Converter technologies*, [MOREnergy Lab, Politecnico di Torino](https://morenergylab.polito.it/wec/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Original GIFs are unmodified.

**From the animation to the model.** Our project isolates vertical heave of one moving body with an ideal fixed PTO reference. It does not simulate the full motion of these devices. A floating two-body model would also need the second body's dynamics and the relative PTO motion.

**Observe and explain:** Identify the two sides of the PTO in each animation. Would one displacement measured from a fixed reference capture their relative motion?

## In this chapter

1. [Project Brief and Supplied Materials](01-project-brief.ipynb)
   - Three supplied buoy options and five PTO damping settings
   - Provided heave model, coefficients, notebook, and motion limit
2. [Predict and Plan](02-predict-and-plan.ipynb)
   - Predict the effects of buoy and damping choices
   - Set common wave forcing and an evaluation window
3. [Compare Fifteen Combinations](03-compare-combinations.ipynb)
   - Captured power and motion for all combinations
   - Fixed-buoy baseline with tuned damping
4. [Select, Check, and Explain](04-select-check-explain.ipynb)
   - Feasible selection and sensitivity checks
   - Notebook, comparison plots, and individual explanation
