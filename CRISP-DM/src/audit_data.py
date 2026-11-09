"""Reproducible Phase 2 source audit; standard library, no external dependencies."""
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
OUT = ROOT / 'artifacts' / 'phase02'


def write_csv(name, rows):
    if not rows:
        return
    with (OUT / name).open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest, columns = [], []
    for name in ['games.csv', 'games_details.csv', 'players.csv', 'ranking.csv', 'teams.csv']:
        path = RAW / name
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            nulls, unique, numeric = Counter(), defaultdict(set), Counter()
            count = 0
            for row in reader:
                count += 1
                for key, value in row.items():
                    if value == '':
                        nulls[key] += 1
                    else:
                        unique[key].add(value)
                        try:
                            numeric[key] += int(math.isfinite(float(value)))
                        except ValueError:
                            pass
            for key in reader.fieldnames:
                columns.append(dict(file=name, column=key, rows=count, missing=nulls[key],
                                    missing_fraction=nulls[key] / count,
                                    distinct_nonmissing=len(unique[key]),
                                    numeric_parseable=numeric[key]))
            manifest.append(dict(file=name, bytes=path.stat().st_size, rows=count,
                                 columns=len(reader.fieldnames), sha256=digest(path)))
    write_csv('file_manifest.csv', manifest)
    write_csv('column_profiles.csv', columns)
    with (RAW / 'games.csv').open(encoding='utf-8-sig', newline='') as f:
        games = list(csv.DictReader(f))
    grouped = defaultdict(list)
    for row in games:
        datetime.strptime(row['GAME_DATE_EST'], '%Y-%m-%d')
        row['GAME_ID'] = row['GAME_ID'].zfill(10)
        grouped[row['GAME_ID']].append(row)
    duplicate_ids = {key for key, rows in grouped.items() if len(rows) > 1}
    duplicate_report = []
    for key in sorted(duplicate_ids):
        rows = grouped[key]
        differing = [c for c in rows[0] if len({r[c] for r in rows}) > 1]
        duplicate_report.append(dict(game_id=key, rows=len(rows), season=rows[0]['SEASON'],
                                     conflicting_columns=';'.join(differing)))
    write_csv('duplicate_conflicts.csv', duplicate_report)
    coverage = []
    for season in sorted({r['SEASON'] for r in games}):
        rows = [r for r in games if r['SEASON'] == season]
        coverage.append(dict(season=season, rows=len(rows), first_date=min(r['GAME_DATE_EST'] for r in rows),
                             last_date=max(r['GAME_DATE_EST'] for r in rows),
                             regular_unique_ids=len({r['GAME_ID'] for r in rows if r['GAME_ID'].startswith('002')})))
    write_csv('season_coverage.csv', coverage)
    exclusions, eligible = Counter(), []
    bad_labels, bad_scores, same_teams, redundant_team_mismatch = 0, 0, 0, 0
    for row in games:
        if row['HOME_TEAM_WINS'] not in {'0', '1'}:
            bad_labels += 1
        if row['PTS_home'] and row['PTS_away']:
            h, a = float(row['PTS_home']), float(row['PTS_away'])
            bad_scores += int(h == a or int(h > a) != int(row['HOME_TEAM_WINS']))
        same_teams += int(row['HOME_TEAM_ID'] == row['VISITOR_TEAM_ID'])
        redundant_team_mismatch += int(row['HOME_TEAM_ID'] != row['TEAM_ID_home'] or row['VISITOR_TEAM_ID'] != row['TEAM_ID_away'])
        if not row['GAME_ID'].startswith('002'):
            exclusions['non_regular_season'] += 1
        elif row['GAME_ID'] in duplicate_ids:
            exclusions['conflicting_duplicate_rows_quarantined'] += 1
        elif not row['PTS_home'] or not row['PTS_away']:
            exclusions['missing_scores'] += 1
        elif int(row['SEASON']) >= 2022:
            exclusions['partial_2022_season'] += 1
        else:
            eligible.append(row)
    assert not any([bad_labels, bad_scores, same_teams, redundant_team_mismatch])
    assert len({r['GAME_ID'] for r in eligible}) == len(eligible)
    partitions = {}
    for split, condition in [('train', lambda s: s <= 2019), ('validation', lambda s: s == 2020), ('test', lambda s: s == 2021)]:
        rows = sorted([r for r in eligible if condition(int(r['SEASON']))], key=lambda r: (r['GAME_DATE_EST'], r['GAME_ID']))
        partitions[split] = dict(rows=len(rows), first_date=rows[0]['GAME_DATE_EST'], last_date=rows[-1]['GAME_DATE_EST'])
        write_csv(f'{split}_game_ids.csv', [dict(game_id=r['GAME_ID'], date=r['GAME_DATE_EST'], season=r['SEASON']) for r in rows])
    assert partitions['train']['last_date'] < partitions['validation']['first_date']
    assert partitions['validation']['last_date'] < partitions['test']['first_date']
    train = [r for r in eligible if int(r['SEASON']) <= 2019]
    train_summary = dict(rows=len(train), home_wins=sum(int(r['HOME_TEAM_WINS']) for r in train))
    train_summary['home_win_rate'] = train_summary['home_wins'] / len(train)
    numeric_summary = []
    for column in ['PTS_home', 'PTS_away', 'FG_PCT_home', 'FG_PCT_away', 'REB_home', 'REB_away']:
        values = [float(r[column]) for r in train if r[column]]
        numeric_summary.append(dict(column=column, count=len(values), mean=statistics.mean(values),
                                    stdev=statistics.stdev(values), min=min(values),
                                    median=statistics.median(values), max=max(values)))
    write_csv('training_descriptive_statistics.csv', numeric_summary)
    write_csv('training_target_by_season.csv', [dict(season=s, games=len(rows), home_win_rate=sum(int(r['HOME_TEAM_WINS']) for r in rows)/len(rows))
              for s in sorted({r['SEASON'] for r in train})
              for rows in [[r for r in train if r['SEASON'] == s]]])
    summary = dict(source='https://www.kaggle.com/datasets/nathanlauga/nba-games',
                   archive_sha256=digest(RAW / 'nba-games.zip') if (RAW / 'nba-games.zip').exists() else None,
                   raw_games=len(games), unique_game_ids=len(grouped), duplicate_groups=len(duplicate_ids),
                   missing_score_rows=sum(not r['PTS_home'] or not r['PTS_away'] for r in games),
                   game_prefix_counts=dict(Counter(r['GAME_ID'][:3] for r in games)),
                   integrity_checks=dict(invalid_labels=bad_labels, score_label_errors=bad_scores,
                                         same_team_games=same_teams, redundant_team_id_errors=redundant_team_mismatch),
                   exclusions=dict(exclusions), eligible_games=len(eligible), partitions=partitions,
                   training_target=train_summary,
                   heldout_policy='Only structural integrity/coverage audited; held-out target rates, plots and performance not reported.')
    assert len(eligible) + sum(exclusions.values()) == len(games)
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == '__main__':
    run()
