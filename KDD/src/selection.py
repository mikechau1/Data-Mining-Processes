"""Inspect the original Kaggle snapshot without changing its contents."""
import hashlib
import importlib.metadata
import json
from datetime import datetime, timezone
from pathlib import Path
import platform

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = 'https://www.kaggle.com/datasets/drgilermo/nba-players-stats'
DOWNLOAD_URL = 'https://www.kaggle.com/api/v1/datasets/download/drgilermo/nba-players-stats'


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    out = ROOT / 'artifacts/selection'
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    profiles = []
    for name in ['Players.csv', 'Seasons_Stats.csv', 'player_data.csv']:
        path = ROOT / 'data/raw' / name
        frame = pd.read_csv(path)
        manifest.append(dict(file=name, bytes=path.stat().st_size, sha256=sha256(path),
                             rows=len(frame), columns=len(frame.columns)))
        for column in frame:
            profiles.append(dict(file=name, column=column, dtype=str(frame[column].dtype),
                                 nulls=int(frame[column].isna().sum()),
                                 null_fraction=float(frame[column].isna().mean()),
                                 distinct=int(frame[column].nunique())))
    pd.DataFrame(manifest).to_csv(out / 'file_manifest.csv', index=False)
    pd.DataFrame(profiles).to_csv(out / 'column_profiles.csv', index=False)
    raw = pd.read_csv(ROOT / 'data/raw/Seasons_Stats.csv')
    valid = raw.loc[raw['Year'].notna() & raw['Player'].notna()].copy()
    valid['Player'] = valid['Player'].str.replace('*', '', regex=False).str.strip()
    valid['Year'] = valid['Year'].astype(int)
    coverage = valid.groupby('Year').agg(rows=('Player', 'size'), names=('Player', 'nunique'))
    coverage.to_csv(out / 'season_coverage.csv')
    valid.groupby('Year').agg({c: lambda x: float(x.isna().mean()) for c in
                             ['MP', '3PA', 'ORB', 'DRB', 'AST', 'STL', 'BLK', 'TOV']}).to_csv(out / 'missingness_by_season.csv')
    keys = ['Year', 'Player']
    repeated = valid.loc[valid.duplicated(keys, keep=False)].sort_values(keys + ['Tm'])
    repeated.to_csv(out / 'repeated_player_seasons.csv', index=False)
    counts = valid.groupby(keys).agg(rows=('Tm', 'size'), teams=('Tm', 'nunique'),
                                    ages=('Age', 'nunique'), tot_rows=('Tm', lambda x: int(x.eq('TOT').sum())))
    counts.loc[counts['rows'] > 1].to_csv(out / 'repeated_key_summary.csv')
    numeric = valid.select_dtypes('number').drop(columns=['Unnamed: 0'], errors='ignore')
    numeric.describe().T.to_csv(out / 'numeric_summary.csv')
    summary = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), source_url=SOURCE_URL,
                   download_url=DOWNLOAD_URL, zip_sha256=sha256(ROOT / 'data/raw/nba-players-stats.zip'),
                   raw_season_rows=len(raw), valid_season_rows=len(valid),
                   separator_or_missing_identity_rows=len(raw) - len(valid),
                   season_min=int(valid['Year'].min()), season_max=int(valid['Year'].max()),
                   distinct_display_names=int(valid['Player'].nunique()),
                   repeated_player_season_groups=int(counts['rows'].gt(1).sum()),
                   multiple_age_groups=int(counts['ages'].gt(1).sum()),
                   tot_rows=int(valid['Tm'].eq('TOT').sum()),
                   empty_columns=raw.columns[raw.isna().all()].tolist(),
                   python=platform.python_version(),
                   packages={name: importlib.metadata.version(name) for name in
                             ['pandas', 'numpy', 'scikit-learn', 'matplotlib', 'joblib']},
                   license_status='Not independently verified; raw data stays local.',
                   identity_limit='Display names are not globally unique career identifiers.')
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == '__main__':
    run()
