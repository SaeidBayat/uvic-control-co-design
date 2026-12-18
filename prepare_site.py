"""Prepare a complete, prebuilt course for the repository's GitHub Pages site."""

from pathlib import Path
import argparse
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--export", type=Path,
                    default=ROOT / "course-source" / "_build" / "html")
SOURCE = parser.parse_args().export.resolve()
DESTINATION = ROOT / "docs"
ORIGIN = "https://www.saeidbayat.com"
BASE_PATH = "/uvic-control-co-design"

if not (SOURCE / "index.html").is_file():
    raise SystemExit("Build course-source with BASE_URL=/uvic-control-co-design first.")

homepage = (SOURCE / "index.html").read_text()
if f'{BASE_PATH}/build/' not in homepage:
    raise SystemExit("The export was not built for this repository's base path.")

if DESTINATION.exists():
    shutil.rmtree(DESTINATION)
shutil.copytree(SOURCE, DESTINATION)

# The pinned MyST exporter leaves iframe URLs unchanged. Publish the standalone
# lab at that stable URL, including all files needed for offline interaction.
interactive_source = ROOT / "course-source" / "assets" / "interactives"
if interactive_source.is_dir():
    shutil.copytree(interactive_source, DESTINATION / "interactives")

# The supported theme captures its temporary local export server as metadata.
# Keep the documented BASE_URL prefix and replace only that metadata origin.
for file in DESTINATION.rglob("*"):
    if file.is_file() and file.suffix in {".html", ".json", ".xml", ".txt"}:
        text = file.read_text()
        updated = text.replace("http://localhost:3000", ORIGIN)
        if updated != text:
            file.write_text(updated)

(DESTINATION / ".nojekyll").touch()
files = sorted(path for path in DESTINATION.rglob("*") if path.is_file())
assert len([p for p in DESTINATION.rglob("*.html")
            if p.relative_to(DESTINATION).parts[0] != "interactives"]) == 46
assert len(list(DESTINATION.rglob("*.ipynb"))) == 32
assert len(list(DESTINATION.rglob("*.zip"))) == 1

archive = ROOT / "uvic-course-publication.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
    for file in files:
        bundle.write(file, file.relative_to(DESTINATION))

print(f"Prepared {len(files)} files in docs/; {archive.stat().st_size:,}-byte archive.")
