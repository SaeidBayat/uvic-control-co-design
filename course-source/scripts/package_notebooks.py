#!/usr/bin/env python3
"""Package runnable student notebooks with their helper, data, and diagrams."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
paths=[ROOT/'coursekit.py',ROOT/'requirements.txt',ROOT/'how-to-use.md',ROOT/'notation.md',ROOT/'references.md',ROOT/'course-outline.md',ROOT/'uvic-curriculum.md']
paths+=sorted(ROOT.glob('[0-9][0-9]_*/*.ipynb'))
paths+=sorted(ROOT.glob('[0-9][0-9]_*/00-index.md'))
paths+=sorted((ROOT/'data').glob('*'))
paths+=sorted((ROOT/'assets'/'diagrams').glob('*'))
paths+=sorted(p for p in (ROOT/'assets'/'interactives').rglob('*') if p.is_file())
paths+=sorted(p for p in (ROOT/'assets'/'animations').rglob('*') if p.is_file())
paths += sorted((ROOT/'scripts').glob('verify_*.py'))
paths += [ROOT/'scripts'/'execute_notebooks.py']
paths += [ROOT/'_build'/'model-verification.json',ROOT/'_build'/'notebook-execution.json',ROOT/'_build'/'review-model-verification.json',ROOT/'_build'/'interactive-verification.json']
out=ROOT/'downloads'/'uvic-ccd-notebooks.zip'
out.parent.mkdir(exist_ok=True)
with ZipFile(out,'w',ZIP_DEFLATED) as archive:
    for path in paths:
        if not path.is_file():raise FileNotFoundError(path)
        relative=path.relative_to(ROOT)
        if relative.parts[0]=='_build':relative=Path('verification-records')/path.name
        archive.write(path,Path('uvic-ccd-notebooks')/relative)
    archive.writestr('uvic-ccd-notebooks/START_HERE.txt',
        'Open how-to-use.md for setup. Keep coursekit.py and data/ beside the chapter folders.\n'
        'Use Python 3.10 or later. Install requirements.txt in a fresh environment, launch JupyterLab, '
        'and run each notebook from top to bottom.\n'
        'For the live slider exercise, open assets/interactives/feedback-lab.html in a browser; '
        'it also works offline.\n'
        'The buoy data are synthetic teaching coefficients. See data/README.md for assumptions.\n')
print(f'Created {out.name}: {out.stat().st_size:,} bytes; {len(paths)} files plus START_HERE.txt')
