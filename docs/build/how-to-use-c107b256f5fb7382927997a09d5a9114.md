# How to Use This Book

These notes are written for fourth-year Mechanical Engineering students with foundations in control, design, and numerical methods. They connect those subjects through a repeated engineering question: **which physical design and controller should we choose together?**

## Read, predict, calculate, explain

Each lesson begins with a question and a small model. Read the worked example, make the prediction **before** running its code, then compare your reasoning with the resulting figure or table. Complete the activity with a partner or on paper. Use the collapsible hints when needed and open the answer checks after making an attempt.

The numbers are deliberately small enough to audit. The two main examples are a mass–spring–damper axis and a simplified heaving buoy. The dimensionless stiffness-allocation example is a separate optimization exercise; its cost is illustrative rather than a hardware price.

## Course materials

- 32 developed section notebooks across eight chapters.
- Worked derivations and examples, prediction questions, guided activities, and practice problems.
- Executable Python examples with saved plots and tables, so reading the website does not require running Python.
- A live slider lab in Section 3.4 for comparing spring stiffness, feedback, motion, and force.
- A shared, readable `coursekit.py`, synthetic project coefficients, explanatory diagrams, and numerical checks.

## Run the notebooks on your computer

Download the [complete notebook and data bundle](downloads/uvic-ccd-notebooks.zip), extract it, and open a terminal **inside the extracted folder**. Keep `coursekit.py` and `data/` beside the chapter directories.

Create an environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. Use the notebook kernel associated with that environment. Run a notebook from its first cell to its last; each section loads its own data and imports rather than relying on another section's hidden state.

The setup cell is collapsed on the website to keep the reading clear. Expand it to inspect imports, then examine the visible calculation cell and `coursekit.py` if you want to see every implementation step. A plot saved in a notebook does not update when you change the code until you run the cell again.

## Work with the figures

In the [interactive feedback lab](03_feedback/04-control-notebook.ipynb#interactive-lab-move-the-sliders), move a slider to update the plots immediately. The notebook bundle also includes `assets/interactives/feedback-lab.html`; open that file in a browser to use the same lab offline.

Before reading a plot, identify the horizontal and vertical quantities, their units, and the fixed test conditions. Distinguish amplitude from RMS and peak-to-peak motion. A dot on a tested grid is an evaluated design; a connecting line is not proof that all intermediate designs were tested.

Figures use colour together with labels or line/marker styles. Meaningful descriptions accompany the explanatory diagrams. If the displayed plot is difficult to read, open its notebook and enlarge the figure rather than trying to infer a value from a tiny image.

## Submit engineering evidence

A useful submission contains the problem statement, model assumptions, complete inputs, baseline rule, result table, plots, constraint margins, and a short interpretation. Record code changes and numerical settings. Distinguish synthetic data from measurements, and numerical verification from physical validation.

## Learning path and further reading

Follow the [13-week course sequence](course-outline.md) or revisit a section from the chapter navigation. The [notation guide](notation.md) provides shared symbols and units. The [reference page](references.md) identifies technical sources and further technical reading.

## Quantitative challenges

Each section also contains a calculation or derivation challenge with complete input values and a worked solution. Try it with units and a brief prediction before opening the solution. Some tasks ask you to identify an infeasible specification or a disconnected design region; an answer need not always be a single “optimal” number.

The worked solutions show intermediate reasoning so you can distinguish an algebra mistake from a modeling mistake. The exercise-verification scripts in the notebook bundle independently check the numerical results. The instructor selects which problems are assigned; the rest form a practice bank.

## Reading figures and tables on a small screen

Result tables can be scrolled horizontally when their columns do not fit. Their headings include physical units. Scientific diagrams include full-size links, and plotted curves use line styles or markers as well as colour. The code is formatted for readability; longer expressions remain horizontally scrollable rather than being cropped from the downloadable notebook.
