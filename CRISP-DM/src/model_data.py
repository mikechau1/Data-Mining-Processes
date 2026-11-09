"""Phase 4: small chronological search; never opens the final-test feature file."""
import csv
import hashlib
import json
import platform
import warnings
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, confusion_matrix, log_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
FOLD_SEASONS = (2017, 2018, 2019)
CANDIDATES = [dict(name='historical_frequency', family='baseline')]
CANDIDATES += [dict(name=f'logistic_C{c}', family='logistic', C=c) for c in (0.01, 0.1, 1.0)]
CANDIDATES += [dict(name=f'hist_leaves{leaves}', family='hist', max_leaf_nodes=leaves,
                   l2_regularization=10.0, max_iter=150, learning_rate=0.05) for leaves in (7, 15)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_partition(split, contract):
    if split not in {'train', 'validation'}:
        raise ValueError('Phase 4 may only load train and validation.')
    path = ROOT / f'data/processed/{split}_features.csv'
    manifest = ROOT / f'artifacts/phase02/{split}_game_ids.csv'
    assert sha(manifest) == contract['partition_manifest_sha256'][split]
    with path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    with manifest.open(newline='') as f:
        identities = list(csv.DictReader(f))
    assert [(r['game_id'], r['date'], r['season']) for r in rows] == [(r['game_id'], r['date'], r['season']) for r in identities]
    for r in rows:
        for col in ('home_source_max_date', 'away_source_max_date', 'home_schedule_max_date', 'away_schedule_max_date'):
            assert not r[col] or r[col] < r['date']
    features = contract['feature_columns']
    assert not set(features) & set(contract['metadata_columns'])
    X = np.array([[float(r[c]) if r[c] else np.nan for c in features] for r in rows])
    y = np.array([int(r['target']) for r in rows])
    assert set(y) == {0, 1} and not np.isinf(X).any()
    return rows, X, y


def estimator(spec):
    if spec['family'] == 'baseline':
        return Pipeline([('impute', SimpleImputer(strategy='median', keep_empty_features=True)),
                         ('model', DummyClassifier(strategy='prior'))])
    if spec['family'] == 'logistic':
        return Pipeline([('impute', SimpleImputer(strategy='median', keep_empty_features=True)),
                         ('scale', StandardScaler()),
                         ('model', LogisticRegression(C=spec['C'], solver='lbfgs', max_iter=2000, random_state=SEED))])
    return Pipeline([('impute', SimpleImputer(strategy='median', keep_empty_features=True)),
                     ('model', HistGradientBoostingClassifier(max_leaf_nodes=spec['max_leaf_nodes'],
                        l2_regularization=spec['l2_regularization'], max_iter=spec['max_iter'],
                        learning_rate=spec['learning_rate'], early_stopping=False, random_state=SEED))])


def metrics(y, probability):
    assert probability.shape == y.shape and np.isfinite(probability).all()
    assert ((probability >= 0) & (probability <= 1)).all()
    labels = (probability >= 0.5).astype(int)
    return dict(log_loss=float(log_loss(y, probability, labels=[0, 1])),
                brier=float(brier_score_loss(y, probability)), auc=float(roc_auc_score(y, probability)),
                accuracy=float(accuracy_score(y, labels)))


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run():
    if (ROOT / 'artifacts/phase05/evaluation_lock.json').exists():
        raise RuntimeError('Final test has been opened. Preserve this frozen experiment; create a new experiment with a new untouched evaluation period for further tuning.')
    out = ROOT / 'artifacts/phase04'
    models = ROOT / 'models'
    out.mkdir(parents=True, exist_ok=True)
    models.mkdir(exist_ok=True)
    contract_path = ROOT / 'artifacts/phase03/feature_contract.json'
    contract = json.loads(contract_path.read_text())
    rows, X, y = load_partition('train', contract)
    val_rows, VX, vy = load_partition('validation', contract)
    season = np.array([int(r['season']) for r in rows])
    protocol = dict(seed=SEED, folds=list(FOLD_SEASONS), candidates=CANDIDATES,
                    feature_columns=contract['feature_columns'], metric='log_loss', threshold=0.5,
                    tuning='Pooled per-game log loss over three expanding season folds; exact ties by candidate name.',
                    family_selection='Best configuration per family from CV, then smallest separate validation log loss; exact ties by name.',
                    calibration='No post-hoc calibration fitted or tuned.', early_stopping=False,
                    final_test_loaded=False, contract_sha256=sha(contract_path))
    protocol_file = out / 'search_protocol.json'
    if protocol_file.exists():
        assert json.loads(protocol_file.read_text()) == protocol, 'Protocol changed: create a versioned new experiment.'
    protocol_file.write_text(json.dumps(protocol, indent=2)+'\n')
    folds, scores, leaderboard = [], [], []
    for s in FOLD_SEASONS:
        tr, va = np.flatnonzero(season < s), np.flatnonzero(season == s)
        assert tr.size and va.size
        assert max(rows[i]['date'] for i in tr) < min(rows[i]['date'] for i in va)
        folds.append((s, tr, va))
    write_csv(out / 'fold_boundaries.csv', [dict(validation_season=s, train_rows=len(tr), validation_rows=len(va),
              train_end=max(rows[i]['date'] for i in tr), validation_start=min(rows[i]['date'] for i in va)) for s,tr,va in folds])
    with warnings.catch_warnings(), threadpool_limits(limits=1):
        warnings.simplefilter('error', ConvergenceWarning)
        for spec in CANDIDATES:
            pooled_y, pooled_p = [], []
            for s, tr, va in folds:
                fitted = estimator(spec).fit(X[tr], y[tr])
                p = fitted.predict_proba(X[va])[:, 1]
                scores.append(dict(candidate=spec['name'], validation_season=s, rows=len(va), **metrics(y[va], p)))
                pooled_y.extend(y[va]); pooled_p.extend(p)
            leaderboard.append(dict(candidate=spec['name'], family=spec['family'],
                                    **metrics(np.array(pooled_y), np.array(pooled_p))))
            print('CV complete:', spec['name'], flush=True)
        winners = []
        for family in ('baseline', 'logistic', 'hist'):
            winner = min((r for r in leaderboard if r['family'] == family), key=lambda r: (r['log_loss'], r['candidate']))
            winners.append(next(s for s in CANDIDATES if s['name'] == winner['candidate']))
        validation, predictions, fitted_by_name = [], [], {}
        for spec in winners:
            fitted = estimator(spec).fit(X, y)
            p = fitted.predict_proba(VX)[:, 1]
            validation.append(dict(candidate=spec['name'], family=spec['family'], rows=len(vy), **metrics(vy, p)))
            fitted_by_name[spec['name']] = fitted
            predictions.extend(dict(game_id=r['game_id'], date=r['date'], candidate=spec['name'], target=int(target), probability=float(prob))
                               for r,target,prob in zip(val_rows,vy,p))
        selected = min(validation, key=lambda r: (r['log_loss'], r['candidate']))
        spec = next(s for s in winners if s['name'] == selected['candidate'])
        candidate_path = models / 'validation_candidate.joblib'
        joblib.dump(fitted_by_name[spec['name']], candidate_path)
        assert np.allclose(joblib.load(candidate_path).predict_proba(VX), fitted_by_name[spec['name']].predict_proba(VX), rtol=0, atol=1e-12)
        # Final refit includes all pre-test labels; no test file is opened here.
        final = estimator(spec).fit(np.vstack([X,VX]), np.concatenate([y,vy]))
        final_path = models / 'frozen_model.joblib'
        joblib.dump(final, final_path)
        assert np.allclose(joblib.load(final_path).predict_proba(X[:3]), final.predict_proba(X[:3]), rtol=0, atol=1e-12)
    write_csv(out / 'cv_fold_scores.csv', scores)
    write_csv(out / 'cv_leaderboard.csv', leaderboard)
    write_csv(out / 'validation_comparison.csv', validation)
    write_csv(out / 'validation_predictions.csv', predictions)
    frozen = dict(selected_spec=spec, validation_selection=selected, feature_columns=contract['feature_columns'],
                  refit_rows=len(y)+len(vy), refit_end=val_rows[-1]['date'], baseline_probability_for_test=float(np.concatenate([y,vy]).mean()),
                  threshold=0.5, model_sha256=sha(final_path), validation_candidate_sha256=sha(candidate_path),
                  contract_sha256=sha(contract_path), input_sha256={s:sha(ROOT / f'data/processed/{s}_features.csv') for s in ('train','validation')},
                  versions=dict(python=platform.python_version(), sklearn=sklearn.__version__, numpy=np.__version__, joblib=joblib.__version__),
                  final_test_loaded=False,
                  phase05_protocol=dict(metric='log_loss', minimum_relative_reduction=0.02,
                    uncertainty='Paired bootstrap of ISO calendar-week clusters, 2000 draws, seed 42; percentile 95% interval for baseline loss minus model loss.',
                    interpretation='Interval crossing zero is inconclusive. Week clusters do not eliminate longer-range team dependence.',
                    calibration='10 equal-width bins; no model recalibration from test results.',
                    slices='Calendar month and team, with counts; descriptive, no model retuning.',
                    history='Daily replay with strictly earlier-date outcomes, frozen fitted parameters.'))
    frozen_path = out / 'frozen_selection.json'
    if frozen_path.exists():
        previous = json.loads(frozen_path.read_text())
        assert previous['selected_spec'] == frozen['selected_spec'], 'Selection changed; preserve prior experiment.'
    frozen_path.write_text(json.dumps(frozen, indent=2)+'\n')
    print(json.dumps(dict(validation_results=validation, selected=spec['name'], refit_rows=frozen['refit_rows'], final_test_loaded=False), indent=2))
    return frozen


if __name__ == '__main__':
    run()
