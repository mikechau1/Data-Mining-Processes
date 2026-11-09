"""Build a self-contained Colab notebook; source snapshot checks are explicit."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def md(text):
    return dict(cell_type='markdown', metadata={}, source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code', metadata={}, source=text.splitlines(keepends=True), execution_count=None, outputs=[])


report = (root / 'reports/02_data_understanding.md').read_text(encoding='utf-8')
acquire = '''from pathlib import Path
import urllib.request
import zipfile
import hashlib

# Works standalone in Colab, or from this repository locally.
ROOT = Path.cwd() if Path.cwd().name == 'CRISP-DM' else Path.cwd() / 'CRISP-DM'
RAW = ROOT / 'data' / 'raw'
RAW.mkdir(parents=True, exist_ok=True)
archive = RAW / 'nba-games.zip'
if not archive.exists():
    urllib.request.urlretrieve('https://www.kaggle.com/api/v1/datasets/download/nathanlauga/nba-games', archive)
expected_hash = '74ac1f3f94b236b3f0e2c3ec212c273f38e0296ea27ec15e358e27e22779c2b3'
actual_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
assert actual_hash == expected_hash, 'Source snapshot changed: stop, document a new version and rerun the audit; do not reuse old findings.'
with zipfile.ZipFile(archive) as z:
    for name in ['games.csv', 'games_details.csv', 'players.csv', 'ranking.csv', 'teams.csv']:
        z.extract(name, RAW)
print('Verified source archive:', actual_hash)
'''
audit = (root / 'src/audit_data.py').read_text(encoding='utf-8').replace("ROOT = Path(__file__).resolve().parents[1]", "# ROOT set by acquisition cell").replace("if __name__ == '__main__':\n    run()", "summary = run()")
plots = (root / 'src/plot_phase02.py').read_text(encoding='utf-8').replace("ROOT = Path(__file__).resolve().parents[1]", "# ROOT set by acquisition cell").replace("if __name__ == '__main__':\n    plot()", "figure_path = plot()\nfrom IPython.display import Image, display\ndisplay(Image(filename=str(figure_path)))")
cells = [md('# CRISP-DM Phase 2 — NBA Data Understanding\n\nRun all cells from a clean Colab runtime. This notebook downloads the selected snapshot, verifies its fingerprint, audits all five files, freezes chronological partitions, and plots training outcomes. It fits no models. The report below describes the verified snapshot; a source mismatch stops execution.'),
         md('## 1. Acquire and fingerprint the source\n\nKaggle access or availability may change. If download fails, obtain the selected archive from Kaggle and place it in `CRISP-DM/data/raw/nba-games.zip`, then rerun. Do not paste credentials into a submitted notebook.'), code(acquire),
         md('## 2. Audit and freeze partitions\n\nThe next cell is the complete versioned audit code. Structural checks read the full snapshot; target exploration uses training only. Raw source files remain unchanged. This cell may take a minute.'), code(audit),
         md('## 3. Training-only visual exploration\n\nMatplotlib and IPython are available in standard Colab runtimes. The figure excludes validation and final-test outcomes.'), code(plots), md(report),
         md('## 4. Manual verification and external review\n\nStudent checks pending: inspect one raw duplicate pair; reconstruct a score/label comparison; confirm a zero-padded game ID; reconcile exclusions; inspect split boundaries; run all cells in clean Colab and save evidence. Obtain two genuine Claude/GPT-5 critiques and save revisions. Local automated execution does not count as student verification or execution in Colab.')]
notebook = dict(cells=cells, metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3'), language_info=dict(name='python'), colab=dict(provenance=[])), nbformat=4, nbformat_minor=4)
target = root / 'notebooks/02_data_understanding.ipynb'
target.write_text(json.dumps(notebook, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('Built', target.name)
