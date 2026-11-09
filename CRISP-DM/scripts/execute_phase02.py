"""Execute Phase 2 in a fresh local Jupyter kernel and save execution evidence."""
import json
import platform
import sys
from pathlib import Path
from datetime import datetime, timezone
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
path = root / 'notebooks/02_data_understanding.ipynb'
notebook = nbformat.read(path, as_version=4)
nbformat.validate(notebook)
client = NotebookClient(notebook, timeout=300, kernel_name='python3', resources={'metadata': {'path': str(root.parent)}})
client.execute()
nbformat.validate(notebook)
nbformat.write(notebook, path)
code_cells = [c for c in notebook.cells if c.cell_type == 'code']
assert all(c.execution_count is not None for c in code_cells)
assert not any(o.output_type == 'error' for c in code_cells for o in c.outputs)
evidence = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), python=sys.version,
                platform=platform.platform(), executed_code_cells=len(code_cells), errors=0,
                environment='Fresh local Jupyter kernel; not Google Colab',
                student_manual_verification='pending', external_claude_gpt5_critique='pending')
(root / 'artifacts/phase02/execution_evidence.json').write_text(json.dumps(evidence, indent=2)+'\n', encoding='utf-8')
print(json.dumps(evidence, indent=2))
