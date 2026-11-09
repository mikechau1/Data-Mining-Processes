"""Execute the notebook in a fresh local kernel and save truthful runtime evidence."""
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import sys

from jupyter_client.kernelspec import KernelSpecManager
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


if __name__ == '__main__':
    path = ROOT / 'notebooks/nba_player_archetypes_kdd.ipynb'
    runtime = ROOT / 'artifacts/runtime'
    runtime.mkdir(parents=True, exist_ok=True)
    kernel = runtime / 'kernel'
    kernel.mkdir(exist_ok=True)
    spec = dict(argv=[sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'],
                display_name='KDD local environment', language='python')
    (kernel / 'kernel.json').write_text(json.dumps(spec), encoding='utf-8')
    manager = KernelSpecManager(kernel_dirs=[str(runtime)])
    client = NotebookClient(nbformat.read(path, as_version=4), timeout=600,
                            kernel_name='kernel', resources={'metadata': {'path': str(ROOT.parent)}},
                            allow_errors=False)
    # Use a local kernel spec without writing to the user's global Jupyter settings.
    from jupyter_client import KernelManager
    client.km = KernelManager(kernel_name='kernel', kernel_spec_manager=manager)
    notebook = client.execute()
    nbformat.write(notebook, path)
    cells = [c for c in notebook.cells if c.cell_type == 'code']
    errors = [output for c in cells for output in c.outputs if output.output_type == 'error']
    evidence = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), environment='local Windows; not Colab',
                    python=platform.python_version(), code_cells=len(cells), errors=len(errors),
                    notebook_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    nbclient=importlib.metadata.version('nbclient'),
                    clean_colab='pending', external_review='pending', student_verification='pending')
    (runtime / 'notebook_execution.json').write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(evidence, indent=2))
