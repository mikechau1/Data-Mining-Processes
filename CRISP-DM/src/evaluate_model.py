"""Phase 5: evaluate the frozen artifact without any fitting or retuning."""
import csv
import hashlib
import json
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.metrics import (accuracy_score, brier_score_loss, confusion_matrix,
                            log_loss, precision_score, recall_score, f1_score, roc_auc_score)
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def per_game_loss(y, p):
    eps = np.finfo(np.float64).eps
    p = np.clip(np.asarray(p, dtype=float), eps, 1-eps)
    return -(y*np.log(p)+(1-y)*np.log1p(-p))


def assess(y, p):
    labels = (p >= 0.5).astype(int)
    return dict(rows=len(y), log_loss=float(log_loss(y, p, labels=[0,1])),
                brier=float(brier_score_loss(y,p)),
                auc=float(roc_auc_score(y,p)) if len(np.unique(y)) == 2 else None,
                accuracy=float(accuracy_score(y,labels)), precision=float(precision_score(y,labels,zero_division=0)),
                recall=float(recall_score(y,labels,zero_division=0)), f1=float(f1_score(y,labels,zero_division=0)))


def week_bootstrap(dates, improvement, draws=2000, seed=42):
    groups = defaultdict(list)
    for i,d in enumerate(dates):
        iso = date.fromisoformat(d).isocalendar()
        groups[(iso.year, iso.week)].append(i)
    keys = sorted(groups)
    totals = np.array([sum(improvement[groups[k]]) for k in keys])
    counts = np.array([len(groups[k]) for k in keys])
    rng = np.random.default_rng(seed)
    sample = rng.integers(0,len(keys), size=(draws,len(keys)))
    estimates = totals[sample].sum(axis=1)/counts[sample].sum(axis=1)
    lo,hi = np.quantile(estimates,[0.025,0.975])
    return dict(mean_loss_reduction=float(np.mean(improvement)), lower95=float(lo), upper95=float(hi),
                weeks=len(keys), draws=draws, seed=seed,
                method='Resample entire ISO-week clusters with replacement; paired per-game baseline-minus-model loss, weighted by resampled game counts.')


def calibration_rows(y, p):
    bins = np.minimum((p*10).astype(int),9)
    result = []
    for b in range(10):
        mask = bins == b
        n = int(mask.sum())
        result.append(dict(bin=b, lower=b/10, upper=(b+1)/10, games=n,
                          mean_probability=float(p[mask].mean()) if n else None,
                          observed_home_win_rate=float(y[mask].mean()) if n else None))
    return result


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def run():
    out = ROOT / 'artifacts/phase05'
    out.mkdir(parents=True,exist_ok=True)
    frozen_path = ROOT / 'artifacts/phase04/frozen_selection.json'
    frozen = json.loads(frozen_path.read_text())
    model_path = ROOT / 'models/frozen_model.joblib'
    contract_path = ROOT / 'artifacts/phase03/feature_contract.json'
    contract = json.loads(contract_path.read_text())
    assert sha(model_path) == frozen['model_sha256'], 'Frozen model changed.'
    assert sha(contract_path) == frozen['contract_sha256'], 'Feature contract changed.'
    assert sklearn.__version__ == frozen['versions']['sklearn'], 'Use the frozen scikit-learn version to load the artifact.'
    for s in ('train','validation'):
        assert sha(ROOT / f'data/processed/{s}_features.csv') == frozen['input_sha256'][s]
    assert frozen['feature_columns'] == contract['feature_columns']
    path = ROOT / 'data/processed/test_features.csv'
    manifest = ROOT / 'artifacts/phase02/test_game_ids.csv'
    assert sha(manifest) == contract['partition_manifest_sha256']['test']
    identity = dict(frozen_selection_sha256=sha(frozen_path), model_sha256=sha(model_path),
                    test_features_sha256=sha(path), test_manifest_sha256=sha(manifest),
                    protocol=frozen['phase05_protocol'])
    lock = out / 'evaluation_lock.json'
    summary_path = out / 'summary.json'
    if lock.exists():
        saved = json.loads(lock.read_text())
        assert saved['identity'] == identity, 'Evaluation inputs changed after test opening; do not retune against this test.'
        if summary_path.exists():
            summary = json.loads(summary_path.read_text())
            for name, fingerprint in summary['artifact_sha256'].items():
                assert sha(out/name) == fingerprint, f'Evaluation artifact changed: {name}'
            print('Reusing cached evaluation for identical frozen inputs; no new test predictions.')
            print(json.dumps(summary,indent=2))
            return summary
    else:
        lock.write_text(json.dumps(dict(first_opened_utc=datetime.now(timezone.utc).isoformat(), identity=identity),indent=2)+'\n')
    with path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    with manifest.open(newline='') as f:
        expected = list(csv.DictReader(f))
    assert [(r['game_id'],r['date'],r['season']) for r in rows] == [(r['game_id'],r['date'],r['season']) for r in expected]
    assert min(r['date'] for r in rows) > frozen['refit_end']
    for r in rows:
        for key in ('home_source_max_date','away_source_max_date','home_schedule_max_date','away_schedule_max_date'):
            assert not r[key] or r[key] < r['date']
    features=frozen['feature_columns']
    assert not set(features) & set(contract['metadata_columns'])
    X=np.array([[float(r[c]) if r[c] else np.nan for c in features] for r in rows])
    y=np.array([int(r['target']) for r in rows])
    model=joblib.load(model_path)
    with threadpool_limits(limits=1):
        p=model.predict_proba(X)[:,1]
    assert np.isfinite(p).all() and ((p>=0)&(p<=1)).all()
    assert sha(model_path) == identity['model_sha256']
    bp=np.full(len(y),frozen['baseline_probability_for_test'])
    model_scores, baseline_scores=assess(y,p),assess(y,bp)
    loss,bloss=per_game_loss(y,p),per_game_loss(y,bp)
    assert np.isclose(loss.mean(),model_scores['log_loss'])
    bootstrap=week_bootstrap([r['date'] for r in rows],bloss-loss)
    relative=(baseline_scores['log_loss']-model_scores['log_loss'])/baseline_scores['log_loss']
    threshold_pass=relative >= frozen['phase05_protocol']['minimum_relative_reduction']
    uncertainty_pass=bootstrap['lower95'] > 0
    calibration=calibration_rows(y,p)
    write_csv(out/'calibration_bins.csv',calibration)
    predictions=[dict(game_id=r['game_id'],date=r['date'],home_team_id=r['home_team_id'],away_team_id=r['away_team_id'],
                      target=int(target),probability=float(prob),baseline_probability=float(base),
                      loss=float(l),baseline_loss=float(b)) for r,target,prob,base,l,b in zip(rows,y,p,bp,loss,bloss)]
    write_csv(out/'test_predictions.csv',predictions)
    slices=[]
    for kind, groups in [('month', sorted({r['date'][:7] for r in rows})),
                         ('team', sorted({r[c] for r in rows for c in ('home_team_id','away_team_id')}))]:
        for group in groups:
            mask=np.array([r['date'][:7]==group if kind=='month' else group in (r['home_team_id'],r['away_team_id']) for r in rows])
            slices.append(dict(slice_type=kind,slice_id=group,**assess(y[mask],p[mask]),
                               baseline_log_loss=float(bloss[mask].mean()),
                               mean_loss_reduction=float((bloss[mask]-loss[mask]).mean())))
    write_csv(out/'slice_metrics.csv',slices)
    write_csv(out/'metrics.csv',[dict(predictor='frozen_model',**model_scores),dict(predictor='pretest_frequency',**baseline_scores)])
    files=['calibration_bins.csv','test_predictions.csv','slice_metrics.csv','metrics.csv']
    summary=dict(model=model_scores,baseline=baseline_scores,relative_log_loss_reduction=relative,
                 bootstrap=bootstrap,confusion_matrix=confusion_matrix(y,p>=0.5,labels=[0,1]).tolist(),
                 confusion_orientation='Rows=true away/home win (0/1), columns=predicted away/home win (0/1).',
                 technical_success=dict(at_least_2_percent_loss_reduction=bool(threshold_pass),
                    positive_lower95_loss_reduction=bool(uncertainty_pass),passed=bool(threshold_pass and uncertainty_pass)),
                 calibration_weighted_absolute_gap=float(sum(r['games']*abs(r['mean_probability']-r['observed_home_win_rate']) for r in calibration if r['games'])/len(y)),
                 evaluation_mode='One locked test evaluation; subsequent identical runs reuse saved results.',
                 business_readiness='Historical demonstration may proceed; deployment, usability, Colab, student verification and external critique still pending.',
                 artifact_sha256={name:sha(out/name) for name in files})
    summary_path.write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    return summary


if __name__ == '__main__':
    run()
