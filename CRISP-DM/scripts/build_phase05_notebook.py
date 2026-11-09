"""Build Phase 5 using the original frozen artifact, never a model refit."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]


def md(text):
    return dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),execution_count=None,outputs=[])


lock=json.loads((root/'artifacts/phase05/evaluation_lock.json').read_text())
model_hash=lock['identity']['model_sha256']
selection_hash=lock['identity']['frozen_selection_sha256']
setup='''from pathlib import Path
import hashlib
import json
import importlib.metadata
import subprocess
import sys

# Install only missing/mismatched direct modeling dependencies, before imports.
required={'scikit-learn':'1.9.1','numpy':'2.5.4','joblib':'1.6.0'}
needed=[]
for package, version in required.items():
    try:
        installed=importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        installed=None
    if installed != version:
        needed.append(f'{package}=={version}')
if needed:
    subprocess.check_call([sys.executable,'-m','pip','install',*needed])

ROOT=Path.cwd() if Path.cwd().name=='CRISP-DM' else Path.cwd()/'CRISP-DM'
paths={'frozen_model.joblib':ROOT/'models/frozen_model.joblib',
       'frozen_selection.json':ROOT/'artifacts/phase04/frozen_selection.json',
       'feature_contract.json':ROOT/'artifacts/phase03/feature_contract.json'}
if not all(p.exists() for p in paths.values()):
    try:
        from google.colab import files
    except ImportError:
        raise RuntimeError('Place the three original frozen artifacts in the documented project paths.')
    print('Upload frozen_model.joblib, frozen_selection.json and feature_contract.json from the project.')
    uploaded=files.upload()
    for name,path in paths.items():
        if name in uploaded:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(uploaded[name])
assert all(p.exists() for p in paths.values()), 'All three frozen artifacts are required.'
'''
setup+=f"assert hashlib.sha256(paths['frozen_model.joblib'].read_bytes()).hexdigest() == '{model_hash}', 'Wrong frozen model.'\n"
setup+=f"assert hashlib.sha256(paths['frozen_selection.json'].read_bytes()).hexdigest() == '{selection_hash}', 'Wrong selection metadata.'\n"
setup+="saved_contract_bytes=paths['feature_contract.json'].read_bytes()\nassert hashlib.sha256(saved_contract_bytes).hexdigest()==json.loads(paths['frozen_selection.json'].read_text())['contract_sha256']\nprint('Original frozen artifacts verified; no model will be fitted.')\n"
phase03=json.loads((root/'notebooks/03_data_preparation.ipynb').read_text(encoding='utf-8'))
prereq=[''.join(c['source']) for c in phase03['cells'] if c['cell_type']=='code'][:3]
prereq[2]+="\n# Preserve original artifact bytes across Windows/Linux newline conventions.\nassert json.loads(paths['feature_contract.json'].read_text()) == json.loads(saved_contract_bytes)\npaths['feature_contract.json'].write_bytes(saved_contract_bytes)\n"
evaluation=(root/'src/evaluate_model.py').read_text(encoding='utf-8').replace('ROOT = Path(__file__).resolve().parents[1]','# ROOT set by setup').replace("if __name__ == '__main__':\n    run()",'evaluation_summary=run()')
tests=(root/'tests/test_evaluate_model.py').read_text(encoding='utf-8').replace('from evaluate_model import per_game_loss, week_bootstrap, calibration_rows, assess','# functions defined above').replace("if __name__ == '__main__':\n    unittest.main()","suite=unittest.defaultTestLoader.loadTestsFromTestCase(EvaluationTests)\nresult=unittest.TextTestRunner(verbosity=2).run(suite)\nassert result.wasSuccessful()")
plot=(root/'src/plot_phase05.py').read_text(encoding='utf-8').replace('ROOT = Path(__file__).resolve().parents[1]','# ROOT set by setup').replace("if __name__ == '__main__':\n    plot()","figure_path=plot()\nfrom IPython.display import Image, display\ndisplay(Image(filename=str(figure_path)))")
cells=[md('# CRISP-DM Phase 5 — Final Evaluation\n\nThis notebook evaluates the original frozen Phase 4 artifact, with no refitting or test-driven model selection. From a fresh Colab runtime, upload the three original artifact files when requested. The dataset and historical features are regenerated from the fingerprinted source. In the project directory, identical saved evaluations are validated and reused. A fresh reconstruction reproduces the same fixed experiment; it does not create a new opportunity to tune on the test.'),md('## Verify dependencies and original frozen artifacts'),code(setup)]
for title,source in zip(['Acquire fingerprinted source','Recreate source audit and frozen splits','Recreate historical features and preserve frozen contract'],prereq):
    cells.extend([md('## '+title),code(source)])
cells.extend([md('## Locked final evaluation'),code(evaluation),md('## Independent evaluation tests'),code(tests),md('## Final-test diagnostic figure'),code(plot),md((root/'reports/05_evaluation.md').read_text(encoding='utf-8')),
              md('## Human review remains pending\n\nRun all cells in clean Colab, independently verify a metric and prediction, and obtain two genuine Claude/GPT-5 critiques with versioned responses and revisions. This notebook records automated evidence, not those human/external reviews.')])
notebook=dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3'),language_info=dict(name='python'),colab=dict(provenance=[])),nbformat=4,nbformat_minor=4)
path=root/'notebooks/05_evaluation.ipynb'
path.write_text(json.dumps(notebook,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('Built',path.name)
