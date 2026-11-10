"""One-time SEMMA Assess stage; requires a frozen pre-assessment model lock."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
import joblib,numpy as np,pandas as pd,sklearn
import matplotlib.pyplot as plt
from sklearn.metrics import (roc_auc_score,average_precision_score,log_loss,brier_score_loss,
                             accuracy_score,precision_score,recall_score,f1_score,confusion_matrix,
                             roc_curve,precision_recall_curve)
from sklearn.calibration import calibration_curve
from sklearn.utils import resample

ROOT=Path(__file__).resolve().parents[1]
TARGET='PitNextLap'; FEATURES=['Compound','LapNumber','Stint','TyreLife','Position','RaceProgress','LapTime (s)']; SEED=42
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def metric_dict(y,p):
    yp=(p>=.5).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,yp,labels=[0,1]).ravel()
    return {'roc_auc':float(roc_auc_score(y,p)),'average_precision':float(average_precision_score(y,p)),
      'log_loss':float(log_loss(y,p,labels=[0,1])),'brier':float(brier_score_loss(y,p)),
      'accuracy_at_0_5':float(accuracy_score(y,yp)),'precision_at_0_5':float(precision_score(y,yp,zero_division=0)),
      'recall_at_0_5':float(recall_score(y,yp,zero_division=0)),'f1_at_0_5':float(f1_score(y,yp,zero_division=0)),
      'tn':int(tn),'fp':int(fp),'fn':int(fn),'tp':int(tp)}
def run(bootstrap_replicates=500):
    out=ROOT/'artifacts/assessment'; out.mkdir(parents=True,exist_ok=True)
    lock_path=ROOT/'artifacts/model/model_lock.json'
    if not lock_path.exists(): raise RuntimeError('No frozen model lock; Assess cannot start.')
    lock=json.loads(lock_path.read_text())
    if lock.get('status')!='frozen_before_assessment' or lock.get('assessment_label_metrics_opened') is not False: raise RuntimeError('Model lock is not valid for first assessment.')
    if sha(ROOT/'models/semma_f1_pitnextlap.joblib')!=lock['model_sha256']: raise RuntimeError('Frozen model checksum mismatch.')
    for path,key in [('artifacts/modify/feature_contract.json','feature_contract_sha256'),('artifacts/sample/sampling_contract.json','sampling_contract_sha256')]:
        if sha(ROOT/path)!=lock[key]: raise RuntimeError(f'Frozen contract changed: {path}')
    p=ROOT/'data/processed/assessment.csv'
    if (out/'assessment_lock.json').exists(): raise RuntimeError('Assessment already opened; reuse the frozen report, do not rescore or retune.')
    df=pd.read_csv(p,dtype={'id':str}); y=pd.to_numeric(df[TARGET],errors='raise').astype(int).to_numpy()
    model=joblib.load(ROOT/'models/semma_f1_pitnextlap.joblib'); pred=model.predict_proba(df[FEATURES])[:,1]
    train=pd.read_csv(ROOT/'data/processed/train.csv',usecols=[TARGET]); prior=float(train[TARGET].mean()); baseline=np.full(len(y),prior)
    metrics={'model':metric_dict(y,pred),'constant_prior_baseline':metric_dict(y,baseline),
             'delta_model_minus_baseline':{'roc_auc':float(roc_auc_score(y,pred)-roc_auc_score(y,baseline)),
               'average_precision':float(average_precision_score(y,pred)-average_precision_score(y,baseline)),
               'log_loss_improvement':float(log_loss(y,baseline,labels=[0,1])-log_loss(y,pred,labels=[0,1])),
               'brier_improvement':float(brier_score_loss(y,baseline)-brier_score_loss(y,pred))}}
    # Bootstrap exact predictor groups as paired resampling units; this does not
    # account for unknown higher-level synthetic generator dependence.
    manifest=pd.read_csv(ROOT/'artifacts/sample/partition_manifest.csv',dtype={'id':str})
    gmap=manifest.set_index('id')['feature_group']; groups=df['id'].map(gmap).astype(str).to_numpy()
    group_rows=pd.Series(np.arange(len(groups))).groupby(pd.Series(groups)).apply(list)
    group_ids=group_rows.index.to_numpy(); rows_per_group=group_rows.to_list()
    rng=np.random.default_rng(SEED); boot=[]
    for b in range(bootstrap_replicates):
        draw=rng.integers(0,len(group_ids),size=len(group_ids)); idx=np.fromiter((row for j in draw for row in rows_per_group[j]),dtype=int)
        if np.unique(y[idx]).size<2: continue
        boot.append([roc_auc_score(y[idx],pred[idx]),average_precision_score(y[idx],pred[idx]),
                     log_loss(y[idx],pred[idx],labels=[0,1]),brier_score_loss(y[idx],pred[idx])])
    boot=np.asarray(boot)
    intervals={name:{'lower_2_5':float(np.quantile(boot[:,i],.025)),'upper_97_5':float(np.quantile(boot[:,i],.975))} for i,name in enumerate(['roc_auc','average_precision','log_loss','brier'])}
    # Calibration diagnostics and predeclared, descriptive slices.
    frac,mean=calibration_curve(y,pred,n_bins=10,strategy='quantile')
    calibration=[{'mean_predicted':float(a),'observed_rate':float(b)} for a,b in zip(mean,frac)]
    calibration_gap=float(np.mean(np.abs(frac-mean)))
    slices=[]
    for field in ['Compound']:
        for level,idx in df.groupby(field,dropna=False).indices.items():
            if len(idx)<100: continue
            yy=y[idx]; pp=pred[idx]
            slices.append({'field':field,'level':str(level),'rows':len(idx),'pit_rate':float(yy.mean()),'roc_auc':float(roc_auc_score(yy,pp)),'brier':float(brier_score_loss(yy,pp))})
    dfout=pd.DataFrame({'id':df['id'],'y_true':y,'p_pit_next_lap':pred,'p_prior_baseline':baseline})
    dfout.to_csv(out/'assessment_predictions.csv',index=False)
    pd.DataFrame(slices).to_csv(out/'compound_slices.csv',index=False)
    result={'assessment_rows':len(y),'pit_rows':int(y.sum()),'pit_rate':float(y.mean()),'model':metrics['model'],'constant_prior_baseline':metrics['constant_prior_baseline'],
      'delta_model_minus_baseline':metrics['delta_model_minus_baseline'],'bootstrap':{'unit':'exact approved-feature groups; paired resampling','replicates_requested':bootstrap_replicates,'replicates_valid':len(boot),'seed':SEED,'intervals_95_percent':intervals,'limitation':'Only exact duplicate grouping is represented; unknown dependence induced by the synthetic generator is not modeled.'},
      'calibration':{'mean_absolute_decile_gap':calibration_gap,'quantile_bins':calibration},'compound_slices':slices,
      'interpretation':'This is a held-out result for synthetic competition rows under the frozen feature assumptions. It is not a real-race forecast, optimal strategy recommendation or causal estimate.',
      'model_lock_sha256':sha(lock_path),'model_sha256':lock['model_sha256'],'assessment_data_sha256':sha(p),'feature_contract_sha256':lock['feature_contract_sha256']}
    (out/'assessment_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    (out/'assessment_lock.json').write_text(json.dumps({'status':'opened_once_and_scored','assessment_data_sha256':sha(p),'result_sha256':sha(out/'assessment_results.json'),'timestamp_utc':pd.Timestamp.now(tz='UTC').isoformat(),'model_lock_sha256':sha(lock_path),'no_model_or_threshold_changes_after_open':True},indent=2)+'\n',encoding='utf-8')
    fig,axes=plt.subplots(1,3,figsize=(15,4.4))
    fpr,tpr,_=roc_curve(y,pred);axes[0].plot(fpr,tpr,label=f"HGB AUC={metrics['model']['roc_auc']:.3f}");axes[0].plot([0,1],[0,1],'--',color='gray');axes[0].set(xlabel='False positive rate',ylabel='True positive rate',title='Assessment ROC');axes[0].legend()
    pr,rc,_=precision_recall_curve(y,pred);axes[1].plot(rc,pr,label=f"AP={metrics['model']['average_precision']:.3f}");axes[1].axhline(y.mean(),linestyle='--',color='gray',label='Prevalence');axes[1].set(xlabel='Recall',ylabel='Precision',title='Assessment precision–recall');axes[1].legend()
    axes[2].plot([0,1],[0,1],'--',color='gray');axes[2].plot(mean,frac,'o-',label=f'gap={calibration_gap:.3f}');axes[2].set(xlabel='Mean predicted probability',ylabel='Observed pit rate',title='Assessment calibration');axes[2].legend()
    fig.tight_layout(); fig.savefig(ROOT/'figures/05_assessment.png',dpi=180);plt.close(fig)
    print(json.dumps(result,indent=2));return result
if __name__=='__main__':run()
