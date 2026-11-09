"""Execute Phase 4 in a fresh local kernel, then record verification evidence."""
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from importlib.metadata import distributions
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
path = root / 'notebooks/04_modeling.ipynb'
notebook = nbformat.read(path, as_version=4)
nbformat.validate(notebook)
NotebookClient(notebook, timeout=300, kernel_name='python3', resources={'metadata': {'path': str(root.parent)}}).execute()
nbformat.validate(notebook)
cells = [c for c in notebook.cells if c.cell_type == 'code']
assert all(c.execution_count is not None for c in cells)
assert not any(o.output_type == 'error' for c in cells for o in c.outputs)
nbformat.write(notebook, path)
evidence = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), python=sys.version,
                platform=platform.platform(), executed_code_cells=len(cells), errors=0,
                environment='Fresh local Jupyter kernel; not Google Colab',
                student_manual_verification='pending', external_claude_gpt5_critique='pending')
(root / 'artifacts/phase04/execution_evidence.json').write_text(json.dumps(evidence, indent=2)+'\n')
packages = sorted((d.metadata['Name'], d.version) for d in distributions())
(root / 'requirements/phase04-lock.txt').write_text('# Verified local Windows Python 3.14 environment; Colab uses its bundled packages.\n'+'\n'.join(f'{n}=={v}' for n,v in packages if n.lower() not in {'pip','setuptools'})+'\n')
print(json.dumps(evidence, indent=2))
