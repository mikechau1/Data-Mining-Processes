"""Frozen historical replay service and CLI; no fitting and no arbitrary feature input."""
import argparse
import csv
import hashlib
import json
import re
import threading
import time
from datetime import date, timedelta, datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import sklearn
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ReplayService:
    def __init__(self, root=ROOT, log_requests=False):
        self.root=Path(root)
        self.lock=threading.RLock()
        self.log_requests=log_requests
        frozen_path=self.root/'artifacts/phase04/frozen_selection.json'
        self.frozen=json.loads(frozen_path.read_text(encoding='utf-8'))
        identity=json.loads((self.root/'artifacts/phase05/evaluation_lock.json').read_text())['identity']
        if sha(frozen_path)!=identity['frozen_selection_sha256']:
            raise ValueError('Frozen selection fingerprint mismatch.')
        model_path=self.root/'models/frozen_model.joblib'
        if sha(model_path)!=self.frozen['model_sha256'] or sha(model_path)!=identity['model_sha256']:
            raise ValueError('Frozen model fingerprint mismatch.')
        contract_path=self.root/'artifacts/phase03/feature_contract.json'
        if sha(contract_path)!=self.frozen['contract_sha256']:
            raise ValueError('Feature contract fingerprint mismatch.')
        self.contract=json.loads(contract_path.read_text())
        if sklearn.__version__!=self.frozen['versions']['sklearn']:
            raise ValueError('Use the frozen scikit-learn version: '+self.frozen['versions']['sklearn'])
        self.features=self.frozen['feature_columns']
        if self.features!=self.contract['feature_columns'] or set(self.features)&set(self.contract['metadata_columns']):
            raise ValueError('Invalid predictor whitelist.')
        feature_path=self.root/'data/processed/test_features.csv'
        if sha(feature_path)!=identity['test_features_sha256']:
            raise ValueError('Historical feature snapshot fingerprint mismatch.')
        manifest=self.root/'artifacts/phase02/test_game_ids.csv'
        if sha(manifest)!=identity['test_manifest_sha256']:
            raise ValueError('Historical game manifest fingerprint mismatch.')
        with feature_path.open(newline='') as f:
            rows=list(csv.DictReader(f))
        with manifest.open(newline='') as f:
            identities=list(csv.DictReader(f))
        if [(r['game_id'],r['date'],r['season']) for r in rows]!=[(r['game_id'],r['date'],r['season']) for r in identities]:
            raise ValueError('Historical rows disagree with frozen manifest.')
        for row in rows:
            if row['date']<=self.frozen['refit_end']:
                raise ValueError('Replay precedes the model training cutoff.')
            for field in ('home_source_max_date','away_source_max_date','home_schedule_max_date','away_schedule_max_date'):
                if row[field] and row[field]>=row['date']:
                    raise ValueError('Feature cutoff violation.')
        self._rows={r['game_id']:r for r in rows}
        self.names={}
        teams=self.root/'data/raw/teams.csv'
        if teams.exists():
            with (self.root/'artifacts/phase02/file_manifest.csv').open(newline='') as f:
                expected=next(r['sha256'] for r in csv.DictReader(f) if r['file']=='teams.csv')
            if sha(teams)!=expected:
                raise ValueError('Team label snapshot fingerprint mismatch.')
            with teams.open(newline='',encoding='utf-8-sig') as f:
                self.names={r['TEAM_ID']:f"{r['CITY']} {r['NICKNAME']}" for r in csv.DictReader(f)}
        # Load only this project's fingerprint-verified artifact; no uploads accepted by the app.
        self._pipeline=joblib.load(model_path)

    def catalog(self):
        return [dict(game_id=r['game_id'],date=r['date'],home_team_id=r['home_team_id'],away_team_id=r['away_team_id'],
                     home_team=self.names.get(r['home_team_id'],r['home_team_id']),away_team=self.names.get(r['away_team_id'],r['away_team_id'])) for r in self._rows.values()]

    def find_matchup(self, day, home, away):
        try:
            parsed=date.fromisoformat(day)
        except (TypeError,ValueError):
            raise ValueError('Date must be YYYY-MM-DD.') from None
        if parsed.isoformat()!=day:
            raise ValueError('Date must be YYYY-MM-DD.')
        if home==away:
            raise ValueError('Home and away teams must differ.')
        matches=[r['game_id'] for r in self._rows.values() if r['date']==day and r['home_team_id']==home and r['away_team_id']==away]
        if len(matches)!=1:
            raise ValueError('Unsupported matchup/date. Choose a listed 2021-22 regular-season game in its original home/away orientation.')
        return matches[0]

    def score_games(self, game_ids):
        started=time.perf_counter()
        if not game_ids:
            raise ValueError('Select at least one supported game.')
        rows=[]
        for game_id in game_ids:
            if not isinstance(game_id,str) or not re.fullmatch(r'\d{10}',game_id):
                raise ValueError('Game ID must be a ten-digit string, including leading zeros.')
            if game_id not in self._rows:
                raise ValueError('Unsupported game. This demonstration covers held-out 2021-22 games only.')
            rows.append(self._rows[game_id])
        X=np.array([[float(r[c]) if r[c] else np.nan for c in self.features] for r in rows])
        with self.lock,threadpool_limits(limits=1):
            p=self._pipeline.predict_proba(X)[:,1]
        if not np.isfinite(p).all() or not ((p>=0)&(p<=1)).all():
            raise RuntimeError('Invalid prediction; refusing to display it.')
        result=[]
        for row,prob in zip(rows,p):
            result.append(dict(game_id=row['game_id'],game_date=row['date'],
                home_team_id=row['home_team_id'],away_team_id=row['away_team_id'],
                home_team=self.names.get(row['home_team_id'],row['home_team_id']),
                away_team=self.names.get(row['away_team_id'],row['away_team_id']),
                home_win_probability=float(prob),away_win_probability=float(1-prob),
                information_available_through=(date.fromisoformat(row['date'])-timedelta(days=1)).isoformat(),
                home_latest_result_date=row['home_source_max_date'] or None,away_latest_result_date=row['away_source_max_date'] or None,
                home_prior_games=int(row['home_history_count_10']),away_prior_games=int(row['away_history_count_10']),
                model_training_end=self.frozen['refit_end'],model_version=self.frozen['model_sha256'],
                mode='Historical daily replay; no current-game outcome is used for this prediction.'))
        if self.log_requests:
            self._log(dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),game_ids=game_ids,
                elapsed_ms=1000*(time.perf_counter()-started),model_version=self.frozen['model_sha256'],status='ok'))
        return result

    def score_game(self, game_id):
        return self.score_games([game_id])[0]

    def observed_result(self, game_id):
        if game_id not in self._rows:
            raise ValueError('Unsupported game.')
        return 'Home team won' if self._rows[game_id]['target']=='1' else 'Away team won'

    def _log(self, record):
        path=self.root/'artifacts/phase06/requests.jsonl'
        path.parent.mkdir(parents=True,exist_ok=True)
        with self.lock,path.open('a',encoding='utf-8') as f:
            f.write(json.dumps(record)+'\n')


def main():
    parser=argparse.ArgumentParser(description='Score a supported historical NBA game using the frozen pipeline.')
    parser.add_argument('--game-id',required=True)
    args=parser.parse_args()
    try:
        result=ReplayService(log_requests=True).score_game(args.game_id)
    except (ValueError,FileNotFoundError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
