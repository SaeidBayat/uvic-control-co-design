#!/usr/bin/env python3
"""Execute the actual student notebooks and retain outputs; fail on any cell error."""
from pathlib import Path
import argparse, json, os, sys, time
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'_build'/'mpl-cache'))
os.environ.setdefault('JUPYTER_PLATFORM_DIRS', '1')
os.environ.setdefault('IPYTHONDIR', str(ROOT/'_build'/'ipython'))
os.environ.setdefault('JUPYTER_RUNTIME_DIR', str(ROOT/'_build'/'jupyter-runtime'))
import nbformat
from nbclient import NotebookClient


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('chapters', nargs='*', help='Optional chapter directories or notebook paths')
    args = parser.parse_args()
    folders = [ROOT/p for p in args.chapters] if args.chapters else sorted(ROOT.glob('[0-9][0-9]_*'))
    files = [p for folder in folders for p in ([folder] if folder.suffix=='.ipynb' else sorted(folder.glob('*.ipynb')))]
    descriptions=json.loads((ROOT/"data"/"figure_descriptions.json").read_text())
    records=[]
    for path in files:
        start=time.monotonic()
        notebook=nbformat.read(path,as_version=4)
        client=NotebookClient(notebook,timeout=180,kernel_name='python3',
                              resources={'metadata':{'path':str(path.parent)}})
        client.execute()
        figure_index=0
        for cell in notebook.cells:
            for output in cell.get("outputs",[]):
                if "image/png" in output.get("data",{}):
                    alt=descriptions[str(path.relative_to(ROOT))][figure_index]
                    output["data"]["text/plain"]=alt
                    output.setdefault("metadata",{}).setdefault("image/png",{})["alt"]=alt
                    figure_index+=1
        assert figure_index==len(descriptions.get(str(path.relative_to(ROOT)),[])),path
        nbformat.write(notebook,path)
        cells=[c for c in notebook.cells if c.cell_type=='code']
        outputs=[o for c in cells for o in c.get('outputs',[])]
        images=sum('image/png' in o.get('data',{}) for o in outputs)
        record={'path':str(path.relative_to(ROOT)), 'code_cells':len(cells),
                'plot_outputs':images,'seconds':round(time.monotonic()-start,2)}
        records.append(record)
        print(f"PASS {record['path']} ({len(cells)} code cells, {images} plots)",flush=True)
    report=ROOT/'_build'/'notebook-execution.json'
    report.parent.mkdir(exist_ok=True)
    prior=json.loads(report.read_text()) if args.chapters and report.exists() else []
    merged={r['path']:r for r in prior}
    merged.update({r['path']:r for r in records})
    report.write_text(json.dumps(sorted(merged.values(),key=lambda r:r['path']),indent=2)+'\n')
    print(f'Executed {len(records)} notebooks successfully.',flush=True)

if __name__=='__main__':
    main()
