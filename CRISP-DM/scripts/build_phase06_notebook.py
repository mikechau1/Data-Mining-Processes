"""Build a Colab-ready scorer/interaction verification notebook without refitting."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]


def md(text):
    return dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),execution_count=None,outputs=[])


phase05=json.loads((root/'notebooks/05_evaluation.ipynb').read_text(encoding='utf-8'))
prerequisites=[''.join(c['source']) for c in phase05['cells'] if c['cell_type']=='code'][:5]
prerequisites[0]=prerequisites[0].replace("'joblib':'1.6.0'", "'joblib':'1.6.0','streamlit':'1.67.0','threadpoolctl':'3.8.0'")
sources={name:(root/name).read_text(encoding='utf-8') for name in ('deployment/score.py','deployment/app.py','tests/test_deployment.py','deployment/requirements.txt')}
materialize="deployment=ROOT/'deployment'\ndeployment.mkdir(parents=True,exist_ok=True)\n"
materialize+='sources='+repr(sources)+'\n'
materialize+="for name, content in sources.items():\n    destination=ROOT/name\n    destination.parent.mkdir(parents=True,exist_ok=True)\n    destination.write_text(content,encoding='utf-8')\nprint('Wrote reproducible deployment sources.')\n"
verify="""import subprocess
import sys
import json
sys.path.insert(0,str(deployment))
from score import ReplayService
service=ReplayService()
first=service.catalog()[0]
prediction=service.score_game(first['game_id'])
print(json.dumps(prediction,indent=2))
result=subprocess.run([sys.executable,str(ROOT/'tests/test_deployment.py')],capture_output=True,text=True,encoding='utf-8',errors='replace')
print(result.stdout+result.stderr)
assert result.returncode==0, 'Deployment tests failed.'
out=ROOT/'artifacts/phase06'
out.mkdir(parents=True,exist_ok=True)
(out/'notebook_example_prediction.json').write_text(json.dumps(prediction,indent=2)+'\\n',encoding='utf-8')
print('Four deployment tests passed, including prediction parity for all 1,230 games.')
print('This notebook verifies scoring and UI interaction; it does not publicly host Streamlit.')
"""
cells=[md('# CRISP-DM Phase 6 — Deployment Verification\n\nThis notebook recreates the original historical replay scorer, demonstrates inference and tests the Streamlit interaction flow. It fits no models. On fresh Colab, supply the original frozen model, selection metadata and feature contract when prompted. Source data is downloaded and verified; original evaluation results are reused locally or reproduced for the identical frozen artifact in a fresh reconstruction. Running the Streamlit web interface locally is documented in the runbook; no public tunnel is opened by this notebook.')]
for title,source in zip(['Verify dependencies and frozen artifacts','Acquire source','Audit and preserve splits','Build original historical features','Validate/reproduce fixed-model evaluation'],prerequisites):
    cells.extend([md('## '+title),code(source)])
cells.extend([md('## Recreate the scoring service and interface'),code(materialize),md('## Score a historical game and verify deployment behavior'),code(verify),
              md((root/'reports/06_deployment.md').read_text(encoding='utf-8')),
              md('## Student delivery work\n\nRun the local Streamlit app for a human walkthrough, save manual verification and clean Colab evidence, obtain genuine external critique/revision rounds, then publish the permitted repository, article and video. Draft files and prompt templates do not establish those tasks are complete.')])
notebook=dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3'),language_info=dict(name='python'),colab=dict(provenance=[])),nbformat=4,nbformat_minor=4)
target=root/'notebooks/06_deployment.ipynb'
target.write_text(json.dumps(notebook,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('Built',target.name)
