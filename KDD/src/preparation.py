"""Conservative player-season reconciliation and interpretable style features."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEYS = ['Year', 'Player']
TOTALS = ['FGA', 'FTA', '3PA', 'ORB', 'DRB', 'AST', 'STL', 'BLK', 'TOV']
FEATURES = ['FGA_per36', 'FTA_per36', 'three_point_attempt_share', 'ORB_per36',
            'DRB_per36', 'AST_per36', 'STL_per36', 'BLK_per36', 'TOV_per36']


def select_seasons(raw, minimum_minutes=500, minimum_games=20):
    """Never sum overlapping TOT/stint rows or collapse ambiguous names."""
    counts = {'raw_rows': len(raw)}
    frame = raw.loc[raw['Year'].notna() & raw['Player'].notna()].copy()
    counts['missing_identity_rows_removed'] = len(raw) - len(frame)
    frame['Player'] = frame['Player'].str.replace('*', '', regex=False).str.strip()
    frame['Year'] = frame['Year'].astype(int)
    in_era = frame['Year'].between(1980, 2017)
    counts['outside_1980_2017_rows_removed'] = int((~in_era).sum())
    frame = frame.loc[in_era].copy()
    # Source index does not distinguish duplicate statistical observations.
    value_columns = [c for c in frame if not c.startswith('Unnamed:')]
    unique = frame.drop_duplicates(subset=value_columns).copy()
    counts['exact_duplicate_rows_removed'] = len(frame) - len(unique)
    accepted, rejected = [], []
    for key, group in unique.groupby(KEYS, sort=True):
        reason = None
        if group['Age'].isna().any() or group['Age'].nunique() != 1:
            reason = 'ambiguous_or_missing_age'
        elif group['Tm'].isna().any():
            reason = 'missing_team'
        elif len(group) == 1:
            accepted.append(group)
        elif group['Tm'].eq('TOT').sum() == 1 and not group['Tm'].duplicated().any():
            total = group.loc[group['Tm'].eq('TOT')]
            stints = group.loc[group['Tm'].ne('TOT')]
            check = ['G', 'MP'] + TOTALS
            # Require total/stint arithmetic for all features used below.
            sums = stints[check].sum(min_count=len(stints))
            if not np.isfinite(total[check].to_numpy(dtype=float)).all() or not np.allclose(
                    total[check].iloc[0].to_numpy(dtype=float), sums.to_numpy(dtype=float), atol=1e-8):
                reason = 'aggregate_stint_mismatch'
            else:
                accepted.append(total)
        else:
            reason = 'ambiguous_team_stints_or_aggregates'
        if reason:
            rejected.append(group.assign(exclusion_reason=reason))
    if not accepted:
        raise ValueError('No unambiguous player-seasons remain.')
    selected = pd.concat(accepted, ignore_index=True)
    quarantine = pd.concat(rejected, ignore_index=True) if rejected else unique.iloc[:0].assign(exclusion_reason='')
    counts['identity_or_aggregate_quarantine_rows'] = len(quarantine)
    counts['reconciled_player_seasons'] = len(selected)
    counts['overlapping_stint_rows_removed'] = len(unique) - len(quarantine) - len(selected)
    needed = ['G', 'MP', 'Age'] + TOTALS
    values = selected[needed].to_numpy(dtype=float)
    invalid = (~np.isfinite(values).all(axis=1) | (values < 0).any(axis=1)
               | selected['3PA'].gt(selected['FGA']).to_numpy()
               | selected['G'].gt(100).to_numpy() | selected['MP'].gt(selected['G'] * 70).to_numpy())
    counts['invalid_numeric_player_seasons_removed'] = int(invalid.sum())
    if invalid.any():
        quarantine = pd.concat([quarantine, selected.loc[invalid].assign(exclusion_reason='invalid_numeric_totals')], ignore_index=True)
    selected = selected.loc[~invalid].copy()
    eligible = selected['MP'].ge(minimum_minutes) & selected['G'].ge(minimum_games) & selected['FGA'].gt(0)
    counts['participation_player_seasons_removed'] = int((~eligible).sum())
    selected = selected.loc[eligible].sort_values(KEYS).reset_index(drop=True)
    counts['eligible_player_seasons'] = len(selected)
    counts['minimum_minutes'] = minimum_minutes
    counts['minimum_games'] = minimum_games
    assert not selected.duplicated(KEYS).any()
    assert counts['raw_rows'] == sum(counts[k] for k in [
        'missing_identity_rows_removed', 'outside_1980_2017_rows_removed',
        'exact_duplicate_rows_removed', 'identity_or_aggregate_quarantine_rows',
        'overlapping_stint_rows_removed', 'invalid_numeric_player_seasons_removed',
        'participation_player_seasons_removed', 'eligible_player_seasons'])
    return selected, quarantine, counts


def raw_features(selected):
    result = pd.DataFrame(index=selected.index)
    for name in TOTALS:
        if name != '3PA':
            result[name + '_per36'] = selected[name] * 36 / selected['MP']
    result['three_point_attempt_share'] = selected['3PA'] / selected['FGA']
    return result[FEATURES]


def transform(selected):
    features = raw_features(selected)
    lower, upper = features.quantile(0.01), features.quantile(0.99)
    clipped = features.clip(lower=lower, upper=upper, axis='columns')
    means = clipped.groupby(selected['Year']).mean()
    scales = clipped.groupby(selected['Year']).std(ddof=0).replace(0, 1)
    normalized = (clipped - means.loc[selected['Year']].set_axis(selected.index)) / scales.loc[selected['Year']].set_axis(selected.index)
    assert np.isfinite(normalized.to_numpy()).all()
    contract = dict(features=FEATURES, era=[1980, 2017], lower_clip=lower.to_dict(),
                    upper_clip=upper.to_dict(), within_season_mean=means.to_dict(orient='index'),
                    within_season_scale=scales.to_dict(orient='index'),
                    normalization='1st/99th percentile clipping, then within-season population z scores',
                    intended_use='Retrospective discovery on this cohort; no unseen-season inference claimed.',
                    excluded_inputs=['Player', 'Tm', 'Pos', 'Age', 'Year', 'MP', 'G', 'PTS', 'PER', 'WS', 'VORP'])
    return features, normalized, contract


def run():
    out = ROOT / 'artifacts/preparation'
    out.mkdir(parents=True, exist_ok=True)
    processed = ROOT / 'data/processed'
    processed.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(ROOT / 'data/raw/Seasons_Stats.csv')
    selected, quarantine, counts = select_seasons(raw)
    features, normalized, contract = transform(selected)
    selected.to_csv(processed / 'player_seasons.csv', index=False)
    features.to_csv(processed / 'raw_features.csv', index=False)
    normalized.to_csv(processed / 'normalized_features.csv', index=False)
    quarantine.to_csv(out / 'quarantine.csv', index=False)
    features.corr().to_csv(out / 'feature_correlations.csv')
    features.describe().T.to_csv(out / 'feature_summary.csv')
    selected.groupby('Year').size().to_csv(out / 'retained_by_season.csv', header=['player_seasons'])
    (out / 'exclusion_counts.json').write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    (out / 'feature_contract.json').write_text(json.dumps(contract, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(counts, indent=2))
    return counts


if __name__ == '__main__':
    run()
