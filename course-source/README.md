# Control Co-Design of Mechanical Systems — UVic

A fourth-year Mechanical Engineering BEng elective with 32 developed Jupyter notebooks across eight chapters. The course contains worked examples, guided Python explorations, prediction activities, practice problems, 32 quantitative challenges with worked solutions, and expandable hints/answer checks. It uses a MyST / Jupyter Book structure and UVic visual identity.

## View locally

```sh
npm ci
npm run dev
```

Open http://localhost:3100. Stop with Ctrl+C. The content server uses port 3101. Nothing is published by these commands.

## Run the learning examples

Install `requirements.txt` in a Python 3.10+ environment, launch JupyterLab, and run a section's cells from top to bottom. Each notebook loads its own inputs and imports `coursekit.py`; it does not rely on another section's kernel state. `how-to-use.md` gives student setup instructions. The ZIP in `downloads/` includes notebooks, helper code, data, diagrams, and verification records.

Website readers can inspect all stored plots and tables without executing Python in the browser. The Python examples are implemented; MATLAB remains a potential future teaching pathway.

## Check and rebuild

```sh
python scripts/make_figures.py
python scripts/execute_notebooks.py
python scripts/verify_models.py
python scripts/verify_review_models.py
python scripts/verify_input_domains.py
python scripts/verify_quantitative_ch1_4.py
python scripts/verify_quantitative_ch5_8.py
python scripts/package_notebooks.py
npm run check
npm run build:site
```

Notebook execution starts local Jupyter kernels. Generated files and verification reports are written to `_build/`. External reference-link checking requires network access. The downloaded theme may emit its existing extra-option metadata warning under MyST 1.7.1.

## Main files

- `index.md`, `course-outline.md`, `uvic-curriculum.md`: course identity, structure, and curriculum connections.
- `how-to-use.md`, `notation.md`, `references.md`: student workflow, model conventions, and sources.
- `01_...` through `08_...`: chapter overviews and 32 canonical section notebooks.
- `coursekit.py`: readable SI-unit models, scoring helpers, and plotting conventions.
- `data/`: explicitly synthetic buoy coefficients and their assumptions.
- `assets/diagrams/`: reproducible scientific diagrams; `assets/` also contains the cover and official UVic identity assets.
- `scripts/`: notebook execution, independent model checks, diagram creation, and student-bundle packaging.
- `AUTHORING_NOTES.md`: scope and maintenance workflow.

## Scientific scope

The mathematical and numerical checks include an exact oscillator solution, mechanical energy accounting, known allocation optima, the complete discrete buoy search, and all fifteen harmonic buoy power predictions checked against independent time integration. These are checks on the stated teaching models, not experimental validation.

The buoy coefficients are synthetic and do not represent measured or validated UVic/PRIMED devices. Its nominal objective is absorbed mechanical power under a regular wave and a steady-state amplitude constraint. Physical validity ranges, electrical losses, broadband hydrodynamics, and deployment safety require further evidence.

## Publication

The course website is hosted at https://saeidbayat.github.io/uvic-control-co-design/ with source and deployment files at https://github.com/SaeidBayat/uvic-control-co-design.

The local publication checkout is `../UVic_CCD_Publication/`. Build the static site with `BASE_URL=/uvic-control-co-design npm run build:site`, then run that checkout's `prepare_site.py --export ../Undergraduate_CCD_Book/_build/html` to refresh its `docs/` folder. Push the updated sources and `docs/` to its `main` branch to update the public book. For the local preview, continue using `npm run dev` without `BASE_URL`.
