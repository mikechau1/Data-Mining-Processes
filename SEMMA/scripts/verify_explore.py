"""Build/execute Explore and verify training-only artifact consistency."""
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime,timezone
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(root/'scripts/build_explore_notebook.py')],check=True)
path=root/'notebooks/02_explore.ipynb'
notebook=nbformat.read(path,as_version=4)
nbformat.validate(notebook)
NotebookClient(notebook,timeout=300,kernel_name='python3',resources={'metadata':{'path':str(root.parent)}}).execute()
nbformat.validate(notebook)
cells=[c for c in notebook.cells if c.cell_type=='code']
assert all(c.execution_count is not None for c in cells)
assert not any(o.output_type=='error' for c in cells for o in c.outputs)
nbformat.write(notebook,path)
sample=json.loads((root/'artifacts/sample/sampling_contract.json').read_text())
summary=json.loads((root/'artifacts/explore/summary.json').read_text())
assert summary['training_rows']==sample['partition_rows']['train']
assert summary['training_pit_rows']==sample['training_target']['positives']
record=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),executed_code_cells=len(cells),errors=0,
             data='Actual uploaded F1 competition snapshot, training only',environment='Fresh local Jupyter kernel; not Google Colab',
             assessment_target_exploration=False,models_fitted=False,student_verification='pending',external_critic='pending')
(root/'artifacts/verification/explore_verification.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,indent=2))
