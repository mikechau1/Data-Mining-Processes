"""Freeze a conservative feature contract and audit reduced-feature partition overlap."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
TARGET='PitNextLap'
FEATURES=['Compound','LapNumber','Stint','TyreLife','Position','RaceProgress','LapTime (s)']
NUMERIC=['LapNumber','Stint','TyreLife','Position','RaceProgress','LapTime (s)']
CATEGORICAL=['Compound']

def file_sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hash_rows(frame):
    values=pd.util.hash_pandas_object(frame[FEATURES],index=False,categorize=True).to_numpy(dtype='uint64')
    return pd.Series(values).map(lambda value:f'{value:016x}').tolist()

def run(root=ROOT):
    root=Path(root); contract=json.loads((root/'artifacts/sample/sampling_contract.json').read_text())
    if (root/'artifacts/model/model_lock.json').exists() or (root/'artifacts/assessment/assessment_lock.json').exists():
        raise RuntimeError('Model selection is already frozen; do not modify features in this experiment. Start a separately versioned experiment.')
    frames=[]
    for split in ['train','validation','assessment']:
        p=root/f'data/processed/{split}.csv'; frame=pd.read_csv(p)
        frames.append((split,frame))
    missing=set(FEATURES+[TARGET])-set(frames[0][1].columns)
    if missing: raise ValueError(f'Missing required columns: {sorted(missing)}')
    source_profiles=pd.read_csv(root/'artifacts/sample/column_profiles.csv')
    unavailable={'id','PitNextLap','PitStop','LapTime_Delta','Cumulative_Degradation','Position_Change','Driver','Race','Year'}
    if set(FEATURES)&unavailable: raise ValueError('Feature whitelist violates exclusion register.')
    hashes=[]; all_counts={}
    for split,frame in frames:
        h=hash_rows(frame); hashes.extend(zip(h,[split]*len(h)))
        all_counts[split]=len(frame)
    overlap=pd.DataFrame(hashes,columns=['reduced_feature_hash','split']).groupby('reduced_feature_hash').agg(splits=('split','nunique'),rows=('split','size'))
    cross=int((overlap.splits>1).sum()); within=int((overlap.rows>1).sum())
    if cross:
        raise RuntimeError(f'{cross} reduced-feature duplicates cross frozen partitions. Stop before modeling and redesign the split without viewing assessment outcomes.')
    contract_out={
      'status':'frozen_before_modeling','target':TARGET,'prediction_boundary':'End of supplied current lap; predict pit on next lap (assumption, not verified live telemetry).',
      'features':FEATURES,'numeric_features':NUMERIC,'categorical_features':CATEGORICAL,
      'excluded':{'id':'metadata; never a predictor','PitNextLap':'target','PitStop':'timing and meaning unresolved','LapTime_Delta':'derivation timing unresolved','Cumulative_Degradation':'derivation timing unresolved','Position_Change':'derivation timing unresolved','Driver/Race/Year':'synthetic identity/event semantics unresolved'},
      'transformations':'Median imputation and standard scaling for numeric features; most-frequent imputation and one-hot encoding with unknown-category handling for Compound; fitted within each training fold.',
      'class_balance':'Natural prevalence retained; no resampling or class weights in primary experiment.',
      'partition_rows':all_counts,'reduced_feature_exact_duplicate_groups_within_partitions':within,'reduced_feature_exact_duplicate_groups_cross_partitions':cross,
      'sampling_contract_sha256':file_sha(root/'artifacts/sample/sampling_contract.json'),
      'assessed_before_modeling':False,
      'feature_semantics_note':'Supplied columns are synthetic competition fields; no claim of real race identity or real-time operational availability.'}
    out=root/'artifacts/modify'; out.mkdir(parents=True,exist_ok=True)
    p=out/'feature_contract.json'; p.write_text(json.dumps(contract_out,indent=2)+'\n',encoding='utf-8')
    (out/'reduced_duplicate_audit.json').write_text(json.dumps({'rows_scanned':sum(all_counts.values()),'features':FEATURES,'cross_partition_duplicate_groups':cross,'within_partition_duplicate_groups':within,'result':'PASS; no exact reduced-feature vectors cross partitions'},indent=2)+'\n',encoding='utf-8')
    print(json.dumps(contract_out,indent=2)); return contract_out

if __name__=='__main__': run()
