"""Local historical similarity service for the fitted KDD cohort."""
import argparse
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from mining import apply_contract

ROOT = Path(__file__).resolve().parents[1]
GROUP_NAMES = {
    0: 'Rebounding and interior activity',
    1: 'Perimeter shot mix and low turnovers',
    2: 'Playmaking and ball activity',
}


class Explorer:
    def __init__(self, root=ROOT):
        root = Path(root)
        self.summary = json.loads((root / 'artifacts/mining/summary.json').read_text())
        path = root / 'models/archetypes.joblib'
        if hashlib.sha256(path.read_bytes()).hexdigest() != self.summary['model_sha256']:
            raise ValueError('Model fingerprint mismatch; regenerate the matching analysis artifacts.')
        self.bundle = joblib.load(path)
        source = root / 'data/raw/Seasons_Stats.csv'
        if hashlib.sha256(source.read_bytes()).hexdigest() != self.bundle['source_sha256']:
            raise ValueError('Source fingerprint mismatch.')
        cohort_path = root / 'data/processed/player_seasons.csv'
        if hashlib.sha256(cohort_path.read_bytes()).hexdigest() != self.bundle['cohort_sha256']:
            raise ValueError('Cohort fingerprint mismatch; rerun preparation and mining together.')
        self.cohort = pd.read_csv(cohort_path)
        if self.cohort.duplicated(['Year', 'Player']).any() or len(self.cohort) != self.summary['player_seasons']:
            raise ValueError('Invalid cohort; rerun preparation and mining together.')
        self.values = apply_contract(self.cohort, self.bundle['feature_contract'])
        if not np.isfinite(self.values).all():
            raise ValueError('Nonfinite style features.')
        self.labels = self.bundle['model'].predict(self.values)

    def query(self, player, year, limit=5):
        if not isinstance(limit, int) or not 1 <= limit <= 20:
            raise ValueError('Neighbor count must be an integer from 1 to 20.')
        matches = self.cohort.index[self.cohort['Player'].eq(player) & self.cohort['Year'].eq(year)]
        if len(matches) != 1:
            raise ValueError('Choose an eligible player-season from the catalog.')
        index = matches[0]
        distances = np.linalg.norm(self.values - self.values[index], axis=1)
        # Exclude all seasons sharing the query display name, including the query.
        distances[self.cohort['Player'].eq(player)] = np.inf
        order = np.argsort(distances, kind='stable')
        neighbors = self.cohort.iloc[order][['Year', 'Player', 'Pos']].assign(distance=distances[order])
        # One season per other display name, with deterministic tie breaking.
        neighbors = neighbors.loc[np.isfinite(neighbors['distance'])].drop_duplicates('Player').head(limit)
        group = int(self.labels[index])
        centroid_distances = np.sort(self.bundle['model'].transform(self.values[index:index + 1])[0])
        margin = float((centroid_distances[1] - centroid_distances[0]) / max(centroid_distances[1], 1e-12))
        return dict(player=player, season_end_year=int(year), cluster=group,
                    descriptive_label=GROUP_NAMES.get(group, f'Group {group}'),
                    relative_distance_margin=margin,
                    normalized_features=dict(zip(self.bundle['features'], self.values[index].tolist())),
                    neighbors=neighbors.to_dict(orient='records'),
                    comparison='Euclidean distance in nine clipped, within-season normalized style features. Lower is closer.',
                    limitation='Historical statistical similarity; not player quality, probability, or tactical interchangeability.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--player', required=True)
    parser.add_argument('--year', type=int, required=True)
    parser.add_argument('--limit', type=int, default=5)
    args = parser.parse_args()
    print(json.dumps(Explorer().query(args.player, args.year, args.limit), indent=2))
