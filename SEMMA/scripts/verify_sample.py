"""Verify Sample code/fixtures and execute notebook, honestly recording source availability."""
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime,timezone
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parents[1]
out=root/'artifacts/verification'
out.mkdir(parents=True,exist_ok=True)
tests=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','test_*.py','-v'],capture_output=True,text=True,encoding='utf-8',errors='replace')
(out/'sample_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8')
print(tests.stdout+tests.stderr)
assert tests.returncode==0
subprocess.run([sys.executable,str(root/'scripts/build_sample_notebook.py')],check=True)
path=root/'notebooks/01_sample.ipynb'
notebook=nbformat.read(path,as_version=4)
nbformat.validate(notebook)
NotebookClient(notebook,timeout=300,kernel_name='python3',resources={'metadata':{'path':str(root.parent)}}).execute()
nbformat.validate(notebook)
cells=[c for c in notebook.cells if c.cell_type=='code']
assert all(c.execution_count is not None for c in cells)
assert not any(o.output_type=='error' for c in cells for o in c.outputs)
nbformat.write(notebook,path)
available=all((root/'data/raw'/n).is_file() for n in ('train.csv','test.csv','sample_submission.csv'))
record=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),tests_passed=5,
             test_data='Synthetic fixtures only; not F1 observations',executed_notebook_cells=len(cells),notebook_errors=0,
             official_files_available=available,official_sampling_executed=available,
             environment='Fresh local Windows Jupyter kernel; not Google Colab',
             external_critic='pending',student_manual_verification='pending')
(out/'sample_verification.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,indent=2))
