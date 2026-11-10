"""Validate official files and freeze duplicate-group-aware development partitions."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.model_selection import StratifiedGroupKFold

ROOT=Path(__file__).resolve().parents[1]
TARGET='PitNextLap'
SEED=42
# Group on the final, conservative feature representation. Grouping on every
# source column can let identical model inputs leak across partitions when an
# excluded source field differs.
GROUP_FEATURES=['Compound','LapNumber','Stint','TyreLife','Position','RaceProgress','LapTime (s)']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_files(train, competition_test, submission):
    for name,frame in [('train',train),('competition_test',competition_test),('submission',submission)]:
        if 'id' not in frame or frame['id'].isna().any() or frame['id'].astype(str).duplicated().any():
            raise ValueError(f'{name}: IDs must exist, be nonmissing and unique.')
        if frame.empty:
            raise ValueError(f'{name}: empty file.')
    if TARGET not in train:
        raise ValueError('Training target missing.')
    values=pd.to_numeric(train[TARGET],errors='raise')
    if values.isna().any() or not values.isin([0,1]).all() or values.nunique()!=2:
        raise ValueError('Training labels must contain both classes and only 0/1, with no missing values.')
    if TARGET in competition_test:
        raise ValueError('Competition test unexpectedly includes labels; inspect source before proceeding.')
    if set(train.columns)-{TARGET}!=set(competition_test.columns):
        raise ValueError('Train/test predictor schemas disagree.')
    if set(submission.columns)!={'id',TARGET}:
        raise ValueError('Unexpected sample submission schema.')
    if submission['id'].astype(str).tolist()!=competition_test['id'].astype(str).tolist():
        raise ValueError('Submission IDs/order disagree with competition test.')
    if set(train['id'].astype(str)) & set(competition_test['id'].astype(str)):
        raise ValueError('Training and competition-test IDs overlap.')
    if 'Normalized_TyreLife' in train:
        raise ValueError('Unexpected target-revealing field; verify the selected competition snapshot.')
    features=[c for c in train if c not in ('id',TARGET)]
    if not features:
        raise ValueError('No predictors available.')
    return features


def feature_groups(frame, features):
    # pandas' vectorized row hash avoids a slow Python JSON serialization for
    # 439k rows. The exact feature tuple remains the grouping unit; the hash is
    # an efficient identifier under the pinned pandas runtime.
    return pd.util.hash_pandas_object(frame[features],index=False,categorize=True).map(lambda v:f'{v:016x}').to_numpy()


def make_partitions(train, features):
    y=pd.to_numeric(train[TARGET]).astype(int).to_numpy()
    groups=feature_groups(train,features)
    if len(np.unique(groups))<5 or min(np.bincount(y,minlength=2))<5:
        raise ValueError('Not enough feature groups/class examples for five-fold partitioning.')
    splitter=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED)
    fold=np.full(len(train),-1,dtype=int)
    for number,(_,held) in enumerate(splitter.split(np.zeros(len(y)),y,groups)):
        fold[held]=number
    split=np.where(fold==0,'assessment',np.where(fold==1,'validation','train'))
    result=pd.DataFrame({'id':train['id'].astype(str).to_numpy(),'split':split,'feature_group':groups})
    if (fold<0).any() or result['id'].duplicated().any():
        raise RuntimeError('Partition assignment incomplete or IDs duplicated.')
    for name in ('train','validation','assessment'):
        if set(y[split==name])!={0,1}:
            raise ValueError('A partition lacks a class; revise the design before modeling.')
    if result.groupby('feature_group')['split'].nunique().max()!=1:
        raise RuntimeError('Identical feature groups cross partitions.')
    return result


def run(root=ROOT):
    root=Path(root)
    raw=root/'data/raw'
    names=['train.csv','test.csv','sample_submission.csv']
    missing=[n for n in names if not (raw/n).is_file()]
    if missing:
        raise FileNotFoundError('Official Kaggle files missing: '+', '.join(missing)+'. Place them in SEMMA/data/raw; no analysis has run.')
    source_hashes={name:sha(raw/name) for name in names}
    out=root/'artifacts/sample'
    contract_path=out/'sampling_contract.json'
    source_columns=list(pd.read_csv(raw/'train.csv',nrows=0).columns)
    features=[c for c in source_columns if c not in ('id',TARGET)]
    group_features=GROUP_FEATURES
    if root.resolve()!=ROOT.resolve() and not set(group_features).issubset(set(features)):
        # Isolated unit-test fixtures use a deliberately smaller schema.
        group_features=features
    group_key=('pandas vectorized 64-bit row hash of conservative modeling-feature vector; Compound,LapNumber,Stint,TyreLife,Position,RaceProgress,LapTime (s); pandas version pinned in contract'
               if group_features==GROUP_FEATURES else 'pandas vectorized row hash of synthetic fixture feature vector')
    protocol=dict(seed=SEED,method='StratifiedGroupKFold, five folds; fold 0 assessment, fold 1 validation, others train',
                  group_key=group_key,
                  approximate_fractions=dict(train=0.6,validation=0.2,assessment=0.2),
                  target=TARGET,primary_estimand='Ranking independent synthetic competition rows from the same generation distribution',
                  prospective_real_race_claim=False)
    expected=dict(source_sha256=source_hashes,protocol=protocol)
    if contract_path.exists():
        saved=json.loads(contract_path.read_text())
        if saved['source_sha256']!=source_hashes or saved['protocol']!=protocol:
            raise ValueError('Frozen sampling source/protocol changed. Preserve the old experiment and version a new one.')
        for name,fingerprint in saved['output_sha256'].items():
            if sha(root/name)!=fingerprint:
                raise ValueError('Frozen sampling output changed: '+name)
        print('Reusing fingerprint-verified frozen sampling outputs.')
        return saved
    train=pd.read_csv(raw/'train.csv',dtype={'id':str})
    competition_test=pd.read_csv(raw/'test.csv',dtype={'id':str})
    submission=pd.read_csv(raw/'sample_submission.csv',dtype={'id':str})
    features=validate_files(train,competition_test,submission)
    missing_group_features=set(group_features)-set(train.columns)
    if missing_group_features:
        raise ValueError('Missing frozen grouping features: '+', '.join(sorted(missing_group_features)))
    partitions=make_partitions(train,group_features)
    out.mkdir(parents=True,exist_ok=True)
    processed=root/'data/processed'
    processed.mkdir(parents=True,exist_ok=True)
    manifest=out/'partition_manifest.csv'
    partitions.to_csv(manifest,index=False)
    outputs=[manifest]
    counts={}
    for name in ('train','validation','assessment'):
        mask=partitions['split'].eq(name).to_numpy()
        destination=processed/f'{name}.csv'
        train.loc[mask].to_csv(destination,index=False)
        outputs.append(destination)
        counts[name]=int(mask.sum())
    profiles=[]
    for name,frame in [('train.csv',train),('test.csv',competition_test),('sample_submission.csv',submission)]:
        for column in frame:
            profiles.append(dict(file=name,column=column,rows=len(frame),dtype=str(frame[column].dtype),missing=int(frame[column].isna().sum()),distinct=int(frame[column].nunique(dropna=True))))
    profile_path=out/'column_profiles.csv'
    pd.DataFrame(profiles).to_csv(profile_path,index=False)
    outputs.append(profile_path)
    # Explore the target rate in training only; other partitions remain sealed for modeling/assessment.
    training_target=pd.to_numeric(train.loc[partitions['split'].eq('train').to_numpy(),TARGET]).astype(int)
    mixed=partitions.assign(label=pd.to_numeric(train[TARGET]).to_numpy()).groupby('feature_group')['label'].nunique()
    result=dict(**expected,observed_file_rows={n:len(f) for n,f in zip(names,[train,competition_test,submission])},
                columns=list(train.columns),features_pending_availability_review=features,partition_rows=counts,
                training_target=dict(positives=int(training_target.sum()),rows=len(training_target),rate=float(training_target.mean())),
                duplicate_feature_groups=int((partitions.groupby('feature_group').size()>1).sum()),
                conflicting_label_groups=int((mixed>1).sum()),
                versions=dict(pandas=pd.__version__,numpy=np.__version__,sklearn=sklearn.__version__),
                output_sha256={p.relative_to(root).as_posix():sha(p) for p in outputs},
                official_kaggle_test='Unlabeled scoring data; never an internal assessment set')
    contract_path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    try:
        run(args.root)
    except (FileNotFoundError,ValueError) as error:
        parser.exit(2,str(error)+'\n')
