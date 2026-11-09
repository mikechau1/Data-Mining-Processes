"""Build a self-contained KDD notebook; running this clears its saved outputs."""
import hashlib
import importlib.metadata
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def markdown(text):
    return dict(cell_type='markdown', metadata={}, source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code', metadata={}, source=text.splitlines(keepends=True), execution_count=None, outputs=[])


def run():
    dependencies = {name: importlib.metadata.version(name) for name in
                    ['pandas', 'numpy', 'scipy', 'scikit-learn', 'matplotlib', 'joblib', 'threadpoolctl', 'streamlit']}
    (ROOT / 'requirements.txt').write_text('# Direct dependencies verified locally; clean Colab compatibility remains pending.\n' +
                                       '\n'.join(f'{name}=={version}' for name, version in dependencies.items()) + '\n', encoding='utf-8')
    files = list((ROOT / 'src').glob('*.py')) + list((ROOT / 'tests').glob('*.py'))
    files += [ROOT / 'scripts' / name for name in ['download_data.py', 'run_pipeline.py']]
    files.append(ROOT / 'app.py')
    payload = {p.relative_to(ROOT).as_posix(): p.read_text(encoding='utf-8') for p in files}
    expected = hashlib.sha256((ROOT / 'data/raw/Seasons_Stats.csv').read_bytes()).hexdigest()
    setup = '''from pathlib import Path
import hashlib
import importlib.metadata
import json
import subprocess
import sys

ROOT = Path.cwd() if Path.cwd().name == 'KDD' else Path.cwd() / 'KDD'
ROOT.mkdir(parents=True, exist_ok=True)
'''
    setup += f'required = {dependencies!r}\n'
    setup += '''needed = []
for package, version in required.items():
    try:
        current = importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        current = None
    if current != version:
        needed.append(f'{package}=={version}')
if needed:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', *needed])
'''
    setup += f'payload = {payload!r}\n'
    setup += '''for relative, text in payload.items():
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_text(encoding='utf-8') == text, 'Source differs from notebook snapshot: ' + relative
    else:
        target.write_text(text, encoding='utf-8')

def run_python(*arguments):
    result = subprocess.run([sys.executable, *arguments], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
    result.check_returncode()

print('Source snapshot verified. No external review or Colab execution is claimed by setup.')
'''
    cells = [markdown('# KDD: NBA Player Archetype Discovery\n\nA complete five-stage historical discovery workflow. The notebook embeds its Python source and downloads the selected Kaggle archive if absent. It verifies the analyzed source fingerprint before running. Dependency installation and source availability in a clean Colab runtime still require verification. Locally saved outputs document local execution only.\n\nRun all cells in order. This notebook refits the exploratory KDD models; it does not touch the separate CRISP-DM project.'),
             markdown('## Recreate the environment and source code'), code(setup),
             markdown('## 1. Selection: acquire and inspect the source'),
             code("run_python('scripts/download_data.py')\n" + f"assert hashlib.sha256((ROOT / 'data/raw/Seasons_Stats.csv').read_bytes()).hexdigest() == {expected!r}, 'Kaggle snapshot changed; inspect before proceeding.'\n" + "run_python('src/selection.py')")]
    cells.append(markdown((ROOT / 'reports/01_selection.md').read_text(encoding='utf-8')))
    cells += [markdown('## 2. Preprocessing and 3. Transformation'), code("run_python('src/preparation.py')")]
    for phase in ['02_preprocessing.md', '03_transformation.md']:
        cells.append(markdown((ROOT / 'reports' / phase).read_text(encoding='utf-8')))
    cells += [markdown('## 4. Data mining and 5. Interpretation/evaluation'), code("run_python('src/mining.py')"),
              code("from IPython.display import Image, display\ndisplay(Image(filename=str(ROOT / 'figures/archetype_profiles.png')))\n")]
    for phase in ['04_data_mining.md', '05_interpretation_evaluation.md']:
        text = (ROOT / 'reports' / phase).read_text(encoding='utf-8')
        text = text.replace('![Centroids and PCA view](../figures/archetype_profiles.png)', 'The figure is displayed above from this runtime.')
        cells.append(markdown(text))
    cells += [markdown('## Demonstration: Michael Jordan, season ending 1996'),
              code("run_python('src/explorer.py', '--player', 'Michael Jordan', '--year', '1996')"),
              markdown('## Behavioral checks, assignment parity and interface checks'),
              code("run_python('-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py', '-v')"),
              markdown('## Review and publication status\n\nIndependently verify a source-to-feature example, inspect exclusions and representatives, run this notebook in clean Colab, and obtain genuine external critique/revisions. Save the actual model names and raw responses. Public hosting, article/video publication and human browser review are separate pending actions. Streamlit AppTest is an automated interface test, not a human usability review.')]
    notebook = dict(cells=cells, metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3'),
                                             language_info=dict(name='python'), colab=dict(provenance=[])), nbformat=4, nbformat_minor=5)
    import nbformat
    instance = nbformat.from_dict(notebook)
    for cell in instance.cells:
        cell.id = hashlib.sha256((cell.cell_type + ''.join(cell.source)).encode()).hexdigest()[:12]
    nbformat.validate(instance)
    nbformat.write(instance, ROOT / 'notebooks/nba_player_archetypes_kdd.ipynb')
    reports = ['01_selection.md', '02_preprocessing.md', '03_transformation.md', '04_data_mining.md', '05_interpretation_evaluation.md']
    report = '# NBA Player Archetype Discovery with KDD\n\nLocal case-study draft. External review and student verification remain pending.\n\n'
    report += '\n\n---\n\n'.join((ROOT / 'reports' / name).read_text(encoding='utf-8') for name in reports)
    (ROOT / 'reports/final_report.md').write_text(report, encoding='utf-8')
    print('Built the self-contained notebook, combined report and direct dependency pins.')


if __name__ == '__main__':
    run()
