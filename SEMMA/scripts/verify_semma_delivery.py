"""Read-only consistency audit for frozen SEMMA deliverables."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
import nbformat,pandas as pd
from sklearn.metrics import roc_auc_score,average_precision_score,log_loss,brier_score_loss,confusion_matrix
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    checks={}
    sample=json.loads((ROOT/'artifacts/sample/sampling_contract.json').read_text())
    checks['source_hashes_match']=all(sha(ROOT/'data/raw'/name)==v for name,v in sample['source_sha256'].items())
    checks['sample_output_hashes_match']=all(sha(ROOT/name)==v for name,v in sample['output_sha256'].items())
    manifest=pd.read_csv(ROOT/'artifacts/sample/partition_manifest.csv')
    checks['no_group_crosses_splits']=bool(manifest.groupby('feature_group')['split'].nunique().max()==1)
    checks['all_rows_partitioned_once']=bool(len(manifest)==sum(sample['partition_rows'].values()) and manifest['id'].is_unique)
    fc=sha(ROOT/'artifacts/modify/feature_contract.json'); model_lock=json.loads((ROOT/'artifacts/model/model_lock.json').read_text())
    assessment_lock=json.loads((ROOT/'artifacts/assessment/assessment_lock.json').read_text())
    result=json.loads((ROOT/'artifacts/assessment/assessment_results.json').read_text())
    checks['feature_contract_locked']=fc==model_lock['feature_contract_sha256']==result['feature_contract_sha256']
    checks['model_hash_locked']=sha(ROOT/'models/semma_f1_pitnextlap.joblib')==model_lock['model_sha256']==result['model_sha256']
    checks['assessment_lock_hashes']=sha(ROOT/'artifacts/model/model_lock.json')==assessment_lock['model_lock_sha256'] and sha(ROOT/'artifacts/assessment/assessment_results.json')==assessment_lock['result_sha256']
    checks['assessment_data_hash_matches']=sha(ROOT/'data/processed/assessment.csv')==assessment_lock['assessment_data_sha256']
    pred=pd.read_csv(ROOT/'artifacts/assessment/assessment_predictions.csv')
    y=pred.y_true.to_numpy();p=pred.p_pit_next_lap.to_numpy();base=pred.p_prior_baseline.to_numpy()
    recomputed={'roc_auc':roc_auc_score(y,p),'average_precision':average_precision_score(y,p),'log_loss':log_loss(y,p,labels=[0,1]),'brier':brier_score_loss(y,p)}
    checks['assessment_metrics_recomputed']=all(abs(recomputed[k]-result['model'][k])<1e-12 for k in recomputed)
    tn,fp,fn,tp=confusion_matrix(y,(p>=.5).astype(int),labels=[0,1]).ravel()
    checks['confusion_matrix_recomputed']=[int(tn),int(fp),int(fn),int(tp)]==[result['model'][k] for k in ['tn','fp','fn','tp']]
    checks['bootstrap_replicates_complete']=result['bootstrap']['replicates_valid']==result['bootstrap']['replicates_requested']==500
    expected=['01_sample.ipynb','02_explore.ipynb','03_modify.ipynb','04_model.ipynb','05_assess.ipynb','06_scoring_demo.ipynb']
    notebook_results={}
    for name in expected:
        nb=nbformat.read(ROOT/'notebooks'/name,as_version=4);nbformat.validate(nb)
        codes=[c for c in nb.cells if c.cell_type=='code']
        errors=[o for c in codes for o in c.get('outputs',[]) if o.get('output_type')=='error']
        notebook_results[name]={'code_cells':len(codes),'executed':all(c.get('execution_count') is not None for c in codes),'errors':len(errors)}
    checks['notebooks_executed_cleanly']=all(v['executed'] and v['errors']==0 for v in notebook_results.values())
    article=(ROOT/'publication/medium_article.md').read_text(encoding='utf-8')
    checks['article_matches_assessment']=all(s in article for s in ['0.9077','0.6960','0.9054–0.9100','0.7068','0.7623'])
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(ROOT/'tests'),'-p','test_*.py','-v'],cwd=REPO,capture_output=True,text=True)
    checks['test_suite_passed']=tests.returncode==0
    ui=json.loads((ROOT/'artifacts/verification/deployment_app_test.json').read_text())
    checks['streamlit_app_interaction']=ui['submitted_form'] and ui['post_submit_exceptions']==0 and ui['probability_displayed'].endswith('%')
    report={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,'notebooks':notebook_results,'test_output':tests.stdout+tests.stderr,'assessment_metrics_recomputed':recomputed,'external_critique':'pending','student_manual_review':'pending','colab_execution':'pending'}
    out=ROOT/'artifacts/verification/delivery_verification.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='test_output'},indent=2))
    if not all(v is True for k,v in checks.items() if isinstance(v,bool)): raise SystemExit('One or more delivery checks failed.')
if __name__=='__main__':main()
