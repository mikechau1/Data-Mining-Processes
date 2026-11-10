"""Build and execute Modify, Model, Assess and scoring notebooks locally."""
import json
from pathlib import Path
import nbformat
from nbclient import NotebookClient
ROOT=Path(__file__).resolve().parents[1]
def md(s):return nbformat.v4.new_markdown_cell(s)
def code(s):return nbformat.v4.new_code_cell(s)
def make(name,title,description,cells,report):
    nb=nbformat.v4.new_notebook(cells=[md(f'# SEMMA — {title}\n\n{description}\n\n**Local execution is not Google Colab verification. External Claude/GPT-5 critiques and student manual review remain pending.**'),*cells,md((ROOT/'reports'/report).read_text(encoding='utf-8'))],metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'},'colab':{'provenance':[]}})
    nbformat.validate(nb); path=ROOT/'notebooks'/name; nbformat.write(nb,path)
    NotebookClient(nb,timeout=300,kernel_name='python3',resources={'metadata':{'path':str(ROOT.parent)}}).execute()
    nbformat.validate(nb); nbformat.write(nb,path)
    if any(o.output_type=='error' for c in nb.cells if c.cell_type=='code' for o in c.outputs): raise RuntimeError(f'Notebook error: {name}')
    return {'notebook':str(path.relative_to(ROOT)),'executed_code_cells':sum(c.cell_type=='code' for c in nb.cells),'errors':0}

def main():
    results=[]
    results.append(make('03_modify.ipynb','Modify','Frozen availability-aware features and representation-level duplicate audit.',[
      code("from pathlib import Path\nimport json,pandas as pd\nROOT=Path.cwd()/'SEMMA' if Path.cwd().name!='SEMMA' else Path.cwd()\ncontract=json.loads((ROOT/'artifacts/modify/feature_contract.json').read_text())\naud=json.loads((ROOT/'artifacts/modify/reduced_duplicate_audit.json').read_text())\nrevision=json.loads((ROOT/'artifacts/modify/partition_revision.json').read_text())\nprint(json.dumps(contract,indent=2))\nprint(json.dumps(aud,indent=2))\nprint(json.dumps(revision,indent=2))\nassert aud['cross_partition_duplicate_groups']==0\nassert contract['status']=='frozen_before_modeling'"),
      code("pd.DataFrame({'feature':contract['features'],'type':['categorical']+['numeric']*6})")],'03_modify.md'))
    results.append(make('04_model.ipynb','Model','Reproducible fold and validation comparison; selected model is frozen before assessment.',[
      code("from pathlib import Path\nimport json,pandas as pd\nROOT=Path.cwd()/'SEMMA' if Path.cwd().name!='SEMMA' else Path.cwd()\ncv=pd.read_csv(ROOT/'artifacts/model/cross_validation_metrics.csv')\nval=pd.read_csv(ROOT/'artifacts/model/validation_metrics.csv')\nlock=json.loads((ROOT/'artifacts/model/model_lock.json').read_text())\nprint('Selected:',lock['selected_model'])\nprint('Assessment labels opened before lock:',lock['assessment_label_metrics_opened'])\ndisplay(cv.groupby('model')[['roc_auc','average_precision','log_loss','brier']].agg(['mean','std']).round(4))\ndisplay(val.round(4))\nassert lock['status']=='frozen_before_assessment'"),
      code("from IPython.display import display\nfrom pathlib import Path\nfrom IPython.display import Image\ndisplay(Image(filename=str(ROOT/'figures/02_training_correlations.png')))" )],'04_model.md'))
    results.append(make('05_assess.ipynb','Assess','One-time evaluation of the frozen estimator on the reserved labeled assessment rows.',[
      code("from pathlib import Path\nimport json,pandas as pd\nfrom IPython.display import Image,display\nROOT=Path.cwd()/'SEMMA' if Path.cwd().name!='SEMMA' else Path.cwd()\nresult=json.loads((ROOT/'artifacts/assessment/assessment_results.json').read_text())\nlock=json.loads((ROOT/'artifacts/assessment/assessment_lock.json').read_text())\nprint(json.dumps({k:v for k,v in result.items() if k not in ['calibration','compound_slices']},indent=2))\ndisplay(pd.DataFrame(result['compound_slices']).round(4))\ndisplay(Image(filename=str(ROOT/'figures/05_assessment.png')))\nassert lock['status']=='opened_once_and_scored'"),
      code("print('Interpretation:',result['interpretation'])\nprint('Bootstrap limitation:',result['bootstrap']['limitation'])\nprint('Do not retune from this partition.')")],'05_assess.md'))
    results.append(make('06_scoring_demo.ipynb','Scoring demonstration','Score one example with the frozen local pipeline and demonstrate validation behavior.',[
      code("from pathlib import Path\nimport sys,pandas as pd\nROOT=Path.cwd()/'SEMMA' if Path.cwd().name!='SEMMA' else Path.cwd()\nsys.path.insert(0,str(ROOT/'deployment'))\nfrom score import score_rows\nexample=pd.read_csv(ROOT/'deployment/example_input.csv')\ndisplay(score_rows(example))"),
      code("try:\n    score_rows(example.drop(columns='Compound'))\nexcept ValueError as exc:\n    print('Expected validation:',exc)\nelse:\n    raise AssertionError('Missing predictor was not rejected')")],'06_deployment.md'))
    dest=ROOT/'artifacts/verification';dest.mkdir(parents=True,exist_ok=True)
    (dest/'later_notebook_verification.json').write_text(json.dumps({'notebooks':results,'environment':'Fresh local Jupyter kernels; not Google Colab','timestamp_utc':pd.Timestamp.now(tz='UTC').isoformat(),'student_manual_verification':'pending','external_critic':'pending'},indent=2)+'\n',encoding='utf-8')
    print(json.dumps(results,indent=2))
if __name__=='__main__':
    import pandas as pd
    main()
