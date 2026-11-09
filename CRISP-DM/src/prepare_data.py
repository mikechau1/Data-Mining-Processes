"""Phase 3: deterministic prior-date features, with no fitted preprocessing."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = (5, 10)
FEATURES = [f'{metric}_diff_{w}' for w in WINDOWS for metric in ('win_rate', 'points_for', 'points_against', 'margin')]
FEATURES += ['season_win_rate_diff']
FEATURES += [f'{side}_{name}' for side in ('home', 'away') for name in
             ('history_count_10', 'no_history', 'rest_days_capped14', 'back_to_back', 'history_gap_count')]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_source():
    raw = ROOT / 'data/raw/games.csv'
    with (ROOT / 'artifacts/phase02/file_manifest.csv').open(newline='') as f:
        expected = next(r['sha256'] for r in csv.DictReader(f) if r['file'] == 'games.csv')
    assert sha(raw) == expected, 'Source changed since Phase 2; stop and re-audit.'
    with raw.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(list)
    for row in rows:
        row['GAME_ID'] = row['GAME_ID'].zfill(10)
        if row['GAME_ID'].startswith('002') and int(row['SEASON']) <= 2021:
            groups[row['GAME_ID']].append(row)
    games, schedule = [], []
    for key, copies in groups.items():
        # Conflicted outcomes stay quarantined; schedule metadata must agree.
        for c in ('GAME_DATE_EST', 'SEASON', 'HOME_TEAM_ID', 'VISITOR_TEAM_ID'):
            assert len({r[c] for r in copies}) == 1, f'Ambiguous schedule: {key}'
        r = copies[0]
        event = dict(game_id=key, date=r['GAME_DATE_EST'], season=int(r['SEASON']),
                     home=r['HOME_TEAM_ID'], away=r['VISITOR_TEAM_ID'])
        schedule.append(event)
        if len(copies) == 1 and r['PTS_home'] and r['PTS_away']:
            games.append(dict(event, home_points=float(r['PTS_home']), away_points=float(r['PTS_away']),
                              target=int(r['HOME_TEAM_WINS'])))
    return games, schedule


def engineer(games, schedule):
    """Replay a date atomically. Only previous dates can contribute results."""
    histories, schedule_history = defaultdict(list), defaultdict(list)
    by_day, schedule_by_day = defaultdict(list), defaultdict(list)
    for g in games:
        by_day[g['date']].append(g)
    for g in schedule:
        schedule_by_day[g['date']].append(g)
    result = []
    for day in sorted(set(by_day) | set(schedule_by_day)):
        for g in sorted(by_day[day], key=lambda r: r['game_id']):
            row = dict(game_id=g['game_id'], date=day, season=g['season'],
                       home_team_id=g['home'], away_team_id=g['away'], target=g['target'])
            teams = {}
            for side in ('home', 'away'):
                key = (g['season'], g[side])
                history, played = histories[key], schedule_history[key]
                assert all(e['date'] < day for e in history)
                assert all(d < day for d in played)
                teams[side] = history
                row[f'{side}_source_max_date'] = history[-1]['date'] if history else ''
                row[f'{side}_schedule_max_date'] = played[-1] if played else ''
                row[f'{side}_history_count_10'] = min(10, len(history))
                row[f'{side}_no_history'] = int(not history)
                rest = (date.fromisoformat(day) - date.fromisoformat(played[-1])).days - 1 if played else None
                assert rest is None or rest >= 0
                row[f'{side}_rest_days_capped14'] = min(rest, 14) if rest is not None else None
                row[f'{side}_back_to_back'] = int(rest == 0)
                row[f'{side}_history_gap_count'] = len(played) - len(history)
                assert row[f'{side}_history_gap_count'] >= 0
            for w in WINDOWS:
                for metric in ('win_rate', 'points_for', 'points_against', 'margin'):
                    values = []
                    for side in ('home', 'away'):
                        h = teams[side][-w:]
                        values.append(sum(e[metric] for e in h) / len(h) if h else (0.5 if metric == 'win_rate' else None))
                    row[f'{metric}_diff_{w}'] = values[0] - values[1] if None not in values else None
            rates = [sum(e['win_rate'] for e in teams[s])/len(teams[s]) if teams[s] else 0.5 for s in ('home', 'away')]
            row['season_win_rate_diff'] = rates[0] - rates[1]
            assert all(row[f] is None or math.isfinite(row[f]) for f in FEATURES)
            result.append(row)
        # Updating only after prediction for the entire date prevents same-day leakage.
        for g in sorted(by_day[day], key=lambda r: r['game_id']):
            for side, pf, pa, win in [('home', g['home_points'], g['away_points'], g['target']),
                                      ('away', g['away_points'], g['home_points'], 1-g['target'])]:
                histories[(g['season'], g[side])].append(dict(date=day, win_rate=win,
                    points_for=pf, points_against=pa, margin=pf-pa))
        for g in sorted(schedule_by_day[day], key=lambda r: r['game_id']):
            for side in ('home', 'away'):
                schedule_history[(g['season'], g[side])].append(day)
    return result


def run():
    out = ROOT / 'artifacts/phase03'
    processed = ROOT / 'data/processed'
    out.mkdir(parents=True, exist_ok=True)
    processed.mkdir(parents=True, exist_ok=True)
    games, schedule = load_source()
    rows = engineer(games, schedule)
    indexed = {r['game_id']: r for r in rows}
    assert len(indexed) == len(rows)
    used, partitions, manifests = set(), {}, {}
    for split in ('train', 'validation', 'test'):
        path = ROOT / f'artifacts/phase02/{split}_game_ids.csv'
        manifests[split] = sha(path)
        with path.open(newline='') as f:
            manifest = list(csv.DictReader(f))
        selected = []
        for m in manifest:
            assert m['game_id'] not in used
            used.add(m['game_id'])
            r = indexed[m['game_id']]
            assert r['date'] == m['date'] and str(r['season']) == m['season']
            selected.append(r)
        with (processed / f'{split}_features.csv').open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(selected)
        partitions[split] = len(selected)
        if split == 'train':
            with (out / 'training_feature_missingness.csv').open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['feature', 'missing', 'rows'])
                writer.writeheader()
                writer.writerows(dict(feature=c, missing=sum(r[c] is None for r in selected), rows=len(selected)) for c in FEATURES)
    assert used == set(indexed), 'Rows lost or added relative to frozen manifests.'
    metadata = dict(feature_columns=FEATURES, metadata_columns=[c for c in rows[0] if c not in FEATURES],
                    windows=list(WINDOWS), seasonal_history_reset=True, rest_cap=14,
                    rest_definition='Full days between scheduled games: calendar difference minus 1; unknown at season start.',
                    partition_rows=partitions, partition_manifest_sha256=manifests,
                    games_sha256=sha(ROOT / 'data/raw/games.csv'),
                    update_policy='Update histories after every date; prior held-out-date outcomes may update state, no model refitting.',
                    preprocessing='No learned imputation, scaling or feature selection fitted. Missing numeric values deferred to fold-local Phase 4 pipeline.')
    (out / 'feature_contract.json').write_text(json.dumps(metadata, indent=2)+'\n')
    print(json.dumps(dict(rows=len(rows), features=len(FEATURES), partitions=partitions,
                         cutoff_violations=0, fitted_preprocessing=False), indent=2))
    return metadata


if __name__ == '__main__':
    run()
