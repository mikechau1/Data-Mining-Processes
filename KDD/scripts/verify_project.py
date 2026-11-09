"""Verify generated KDD delivery artifacts without refitting models."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from urllib.parse import unquote
from urllib.request import urlopen

import nbformat

ROOT = Path(__file__).resolve().parents[1]


def run():
    for path in ROOT.rglob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
    notebook_path = ROOT / 'notebooks/nba_player_archetypes_kdd.ipynb'
    notebook = nbformat.read(notebook_path, as_version=4)
    nbformat.validate(notebook)
    cells = [c for c in notebook.cells if c.cell_type == 'code']
    assert all(c.execution_count is not None for c in cells), 'Notebook cells must all execute.'
    assert not [o for c in cells for o in c.outputs if o.output_type == 'error']
    test_cell = next(c for c in cells if "'unittest', 'discover'" in c.source)
    output = ''.join(o.get('text', '') for o in test_cell.outputs)
    test_count = re.search(r'Ran (\d+) tests?', output)
    assert test_count and re.search(r'\nOK\s', output), output
    broken = []
    for path in ROOT.rglob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf-8')):
            target = unquote(target.strip('<>')).split('#')[0]
            if target and not re.match(r'^\w+://', target) and not (path.parent / target).exists():
                broken.append((str(path.relative_to(ROOT)), target))
    assert not broken, f'Broken links: {broken}'
    summary = json.loads((ROOT / 'artifacts/mining/summary.json').read_text())
    fingerprint = hashlib.sha256((ROOT / 'models/archetypes.joblib').read_bytes()).hexdigest()
    assert fingerprint == summary['model_sha256']
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    out = ROOT / 'artifacts/runtime'
    log = (out / 'http_smoke_output.txt').open('w', encoding='utf-8')
    server = subprocess.Popen([sys.executable, '-m', 'streamlit', 'run', str(ROOT / 'app.py'),
                               '--server.address', '127.0.0.1', '--server.port', str(port),
                               '--server.headless', 'true', '--browser.gatherUsageStats', 'false'],
                              stdout=log, stderr=subprocess.STDOUT,
                              creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    try:
        deadline = time.monotonic() + 30
        healthy = False
        while time.monotonic() < deadline:
            if server.poll() is not None:
                raise RuntimeError('Temporary Streamlit server exited.')
            try:
                with urlopen(f'http://127.0.0.1:{port}/_stcore/health', timeout=1) as response:
                    healthy = response.status == 200
                if healthy:
                    break
            except OSError:
                time.sleep(0.25)
        assert healthy, 'Health endpoint did not become available.'
        with urlopen(f'http://127.0.0.1:{port}/', timeout=3) as response:
            assert response.status == 200 and '<html' in response.read().decode().lower()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
        log.close()
    (out / 'test_output.txt').write_text(output, encoding='utf-8')
    evidence = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),
                    notebook_code_cells=len(cells), notebook_errors=0,
                    behavioral_tests_passed=int(test_count.group(1)), source_syntax='valid',
                    notebook_schema='valid', local_markdown_links='valid', model_hash='matches saved summary',
                    http_health=200, http_root=200, temporary_server='stopped',
                    browser_visual_check='pending; AppTest is automated interface verification',
                    clean_colab='pending', student_verification='pending', external_review='pending',
                    public_hosting='not performed')
    (out / 'verification.json').write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    run()
