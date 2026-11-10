"""Group-aware cross-validation and validation-only model selection for SEMMA."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
import joblib,numpy as np,pandas as pd,sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score,average_precision_score,log_loss,brier_score_loss,
                             accuracy_score,precision_score,recall_score,f1_score)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler

ROOT=Path(__file__).resolve().parents[1]
TARGET='PitNextLap'; SEED=42
FEATURES=['Compound','LapNumber','Stint','TyreLife','Position','RaceProgress','LapTime (s)']
NUMERIC=['LapNumber','Stint','TyreLife','Position','RaceProgress','LapTime (s)']
CATEGORICAL=['Compound']
CONFIGS={
 'prior_baseline':{'kind':'dummy_prior'},
 'logistic_regression':{'kind':'logistic','C':1.0,'max_iter':500},
 'hist_gradient_boosting':{'kind':'hist_gradient_boosting','max_iter':120,'learning_rate':0.08,'max_leaf_nodes':15,'l2_regularization':5.0}
}

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def metrics(y,p):
    pred=(p>=0.5).astype(int)
    return {'roc_auc':float(roc_auc_score(y,p)),'average_precision':float(average_precision_score(y,p)),
            'log_loss':float(log_loss(y,p,labels=[0,1])),'brier':float(brier_score_loss(y,p)),
            'accuracy_at_0_5':float(accuracy_score(y,pred)),'precision_at_0_5':float(precision_score(y,pred,zero_division=0)),
            'recall_at_0_5':float(recall_score(y,pred,zero_division=0)),'f1_at_0_5':float(f1_score(y,pred,zero_division=0))}
def pipeline(name):
    cfg=CONFIGS[name]
    prep=ColumnTransformer([
       ('numeric',Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUMERIC),
       ('categorical',Pipeline([('imputer',SimpleImputer(strategy='most_frequent')),('onehot',OneHotEncoder(handle_unknown='ignore'))]),CATEGORICAL)
    ],remainder='drop',sparse_threshold=0)
    if cfg['kind']=='dummy_prior': model=DummyClassifier(strategy='prior')
    elif cfg['kind']=='logistic': model=LogisticRegression(C=cfg['C'],max_iter=cfg['max_iter'],solver='lbfgs',random_state=SEED)
    else: model=HistGradientBoostingClassifier(max_iter=cfg['max_iter'],learning_rate=cfg['learning_rate'],max_leaf_nodes=cfg['max_leaf_nodes'],l2_regularization=cfg['l2_regularization'],early_stopping=False,random_state=SEED)
    return Pipeline([('preprocess',prep),('model',model)])

def load_split(name):
    f=pd.read_csv(ROOT/f'data/processed/{name}.csv',dtype={'id':str})
    if set(FEATURES+[TARGET,'id'])-set(f.columns): raise ValueError(f'{name}: missing required columns')
    if f[FEATURES].isna().all(axis=None): raise ValueError(f'{name}: all features missing')
    y=pd.to_numeric(f[TARGET],errors='raise').astype(int).to_numpy()
    return f[FEATURES],y,f['id']

def run():
    if (ROOT/'artifacts/assessment/assessment_lock.json').exists():
        raise RuntimeError('Assessment has already been opened; do not refit or overwrite the frozen model. Start a separately versioned experiment.')
    contract=json.loads((ROOT/'artifacts/modify/feature_contract.json').read_text())
    if contract['status']!='frozen_before_modeling' or contract['features']!=FEATURES: raise ValueError('Feature contract is not frozen or differs from this code.')
    sample=json.loads((ROOT/'artifacts/sample/sampling_contract.json').read_text())
    manifest=pd.read_csv(ROOT/'artifacts/sample/partition_manifest.csv',dtype={'id':str})
    group_map=manifest.set_index('id')['feature_group']
    X,y,ids=load_split('train'); groups=ids.map(group_map).astype(str).to_numpy()
    Xv,yv,_=load_split('validation')
    out=ROOT/'artifacts/model'; out.mkdir(parents=True,exist_ok=True)
    models=ROOT/'models'; models.mkdir(exist_ok=True)
    plan={'status':'frozen_before_fit','primary_selection_metric':'validation ROC-AUC; tie-break by validation average precision','cv':'3-fold StratifiedGroupKFold on training only, shuffled seed 42, exact approved-feature groups kept together','candidates':CONFIGS,'preprocessing':'Median imputation + standardization for numeric; most-frequent imputation + one-hot encoding with ignore-unknown for Compound; all fitted inside each fold.','class_balance':'Natural prevalence; no resampling or weights.','threshold':'0.5 shown for descriptive classification metrics only; no operational threshold selected.','assessment_opened':False,'sampling_contract_sha256':sha(ROOT/'artifacts/sample/sampling_contract.json'),'feature_contract_sha256':sha(ROOT/'artifacts/modify/feature_contract.json')}
    plan_path=out/'model_plan.json'
    plan_path.write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
    cv=StratifiedGroupKFold(n_splits=3,shuffle=True,random_state=SEED)
    cv_rows=[]
    for name in CONFIGS:
        for fold,(tr,va) in enumerate(cv.split(X,y,groups),start=1):
            est=pipeline(name); est.fit(X.iloc[tr],y[tr]); p=est.predict_proba(X.iloc[va])[:,1]
            cv_rows.append({'model':name,'fold':fold,'train_rows':len(tr),'validation_rows':len(va),**metrics(y[va],p)})
    cv_frame=pd.DataFrame(cv_rows); cv_frame.to_csv(out/'cross_validation_metrics.csv',index=False)
    summaries={}
    for name,frame in cv_frame.groupby('model'):
        summaries[name]={col:{'mean':float(frame[col].mean()),'sd':float(frame[col].std(ddof=1))} for col in ['roc_auc','average_precision','log_loss','brier']}
    val_rows=[]; val_predictions=pd.DataFrame({'id':load_split('validation')[2],'y_true':yv})
    for name in CONFIGS:
        est=pipeline(name); est.fit(X,y); p=est.predict_proba(Xv)[:,1]
        val_rows.append({'model':name,**metrics(yv,p)})
        val_predictions[name]=p
    val_frame=pd.DataFrame(val_rows).sort_values(['roc_auc','average_precision'],ascending=False)
    val_frame.to_csv(out/'validation_metrics.csv',index=False)
    val_predictions.to_csv(out/'validation_predictions.csv',index=False)
    selected=str(val_frame.iloc[0]['model'])
    # Refit selected configuration on the complete development set only after selection.
    Xdev=pd.concat([X,Xv],ignore_index=True); ydev=np.concatenate([y,yv])
    final=pipeline(selected); final.fit(Xdev,ydev)
    model_path=models/'semma_f1_pitnextlap.joblib'; joblib.dump(final,model_path,compress=3)
    lock={'status':'frozen_before_assessment','selected_model':selected,'selection_rule':plan['primary_selection_metric'],
          'selection_metrics':val_frame.iloc[0].to_dict(),'validation_table':val_frame.to_dict(orient='records'),
          'cv_summary':summaries,'fit_rows_train_plus_validation':len(ydev),'assessment_rows':sample['partition_rows']['assessment'],
          'model_sha256':sha(model_path),'model_plan_sha256':sha(plan_path),'feature_contract_sha256':sha(ROOT/'artifacts/modify/feature_contract.json'),
          'sampling_contract_sha256':sha(ROOT/'artifacts/sample/sampling_contract.json'),'assessment_label_metrics_opened':False,
          'metric_targets':{'constant_prior_roc_auc':0.5,'proposed_minimum_auc_gain':0.05},
          'proposed_auc_target_met_on_validation':bool(float(val_frame.iloc[0]['roc_auc'])>=0.55)}
    (out/'model_lock.json').write_text(json.dumps(lock,indent=2,default=str)+'\n',encoding='utf-8')
    result={'selected_model':selected,'cv_summary':summaries,'validation_metrics':val_frame.to_dict(orient='records'),'lock':lock}
    (out/'model_results.json').write_text(json.dumps(result,indent=2,default=str)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2,default=str)); return result
if __name__=='__main__':run()
