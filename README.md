# Control Co-Design of Mechanical Systems

Fourth-year Mechanical Engineering course materials prepared by Saeid Bayat for UVic.

The course contains eight chapters, 32 executable lesson notebooks, worked examples, quantitative challenges with solutions, and a guided wave-energy co-design project.

- `course-source/`: the MyST/Jupyter Book source, Python helpers, data, and notebook download.
- `docs/`: the static website built from those sources for GitHub Pages.

The scientific models use the assumptions and synthetic data documented within the course. Numerical checks are included with the downloadable notebooks.

GitHub Pages should serve the `main` branch's `/docs` folder. The `.nojekyll` file preserves the generated assets and their directory names.

## Website

https://saeidbayat.github.io/uvic-control-co-design/

## Rebuild

```sh
cd course-source
npm ci
BASE_URL=/uvic-control-co-design npm run build:site
cd ..
python prepare_site.py
```

Commit and push the updated sources and `docs/` to publish changes. `prepare_site.py` fixes the temporary export origin in search-engine metadata and packages the complete website.
