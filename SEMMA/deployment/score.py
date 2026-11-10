"""Score synthetic F1 lap rows with the frozen SEMMA pipeline."""
from pathlib import Path
import argparse,hashlib,json
import joblib,pandas as pd

ROOT=Path(__file__).resolve().parents[1]
FEATURES=['Compound','LapNumber','Stint','TyreLife','Position','RaceProgress','LapTime (s)']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_model():
    lock=json.loads((ROOT/'artifacts/model/model_lock.json').read_text())
    path=ROOT/'models/semma_f1_pitnextlap.joblib'
    if sha(path)!=lock['model_sha256']: raise ValueError('Model artifact checksum does not match frozen lock.')
    return joblib.load(path)
def score_rows(frame):
    missing=set(FEATURES)-set(frame.columns)
    if missing: raise ValueError('Missing required feature(s): '+', '.join(sorted(missing)))
    X=frame[FEATURES].copy()
    for col in FEATURES[1:]:
        X[col]=pd.to_numeric(X[col],errors='coerce')
    if X[FEATURES[1:]].isna().any(axis=None): raise ValueError('Numeric features must be valid numbers; missing values are not accepted by the demo interface.')
    if not X['Compound'].isin(['SOFT','MEDIUM','HARD','INTERMEDIATE','WET']).all(): raise ValueError('Compound must be one of SOFT, MEDIUM, HARD, INTERMEDIATE, WET.')
    if (X['LapNumber']<1).any() or (X['Stint']<1).any() or (X['TyreLife']<0).any() or (~X['Position'].between(1,22)).any() or (~X['RaceProgress'].between(0,1)).any() or (X['LapTime (s)']<=0).any():
        raise ValueError('Input contains a value outside the documented interface ranges.')
    model=load_model(); probabilities=model.predict_proba(X)[:,1]
    result=frame.copy();result['p_pit_next_lap']=probabilities;result['prediction_at_0_5']= (probabilities>=.5).astype(int)
    result['warning']='Synthetic competition model; exploratory probability, not real-race strategy advice.'
    return result
def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--input',type=Path,required=True); parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args(); frame=pd.read_csv(a.input); score_rows(frame).to_csv(a.output,index=False); print(f'Scored {len(frame)} rows to {a.output}')
if __name__=='__main__':main()
