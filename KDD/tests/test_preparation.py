"""Behavioral checks for identity, aggregate arithmetic and normalization."""
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from preparation import FEATURES, TOTALS, select_seasons, transform
from mining import apply_contract, choose_k


def record(player='A', team='TOT', age=25, minutes=1000, games=30):
    return dict(Year=2000, Player=player, Tm=team, Age=age, G=games, MP=minutes,
                **{c: 20 if c == '3PA' else 100 for c in TOTALS})


class PreparationTests(unittest.TestCase):
    def test_trade_aggregate_is_used_once(self):
        total = record()
        first, second = record(team='X'), record(team='Y')
        for column in ['G', 'MP'] + TOTALS:
            first[column] = total[column] * 0.4
            second[column] = total[column] * 0.6
        selected, quarantine, counts = select_seasons(pd.DataFrame([total, first, second]))
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected.iloc[0]['MP'], 1000)
        self.assertEqual(counts['overlapping_stint_rows_removed'], 2)
        self.assertTrue(quarantine.empty)

    def test_conflicting_ages_and_inconsistent_aggregates_are_quarantined(self):
        records = [record(player='Good'), record(player='Collision', age=21), record(player='Collision', age=32),
                   record(player='BadTrade'), record(player='BadTrade', team='X')]
        records[-1]['MP'] = 600
        selected, quarantine, _ = select_seasons(pd.DataFrame(records))
        self.assertEqual(selected['Player'].tolist(), ['Good'])
        self.assertEqual(set(quarantine['exclusion_reason']), {'ambiguous_or_missing_age', 'aggregate_stint_mismatch'})

    def test_threshold_boundaries_and_negative_totals(self):
        records = [record(player='Boundary', minutes=500, games=20), record(player='Low', minutes=499), record(player='Invalid')]
        records[-1]['AST'] = -1
        selected, _, counts = select_seasons(pd.DataFrame(records))
        self.assertEqual(selected['Player'].tolist(), ['Boundary'])
        self.assertEqual(counts['invalid_numeric_player_seasons_removed'], 1)

    def test_contract_reproduces_features_and_ignores_position(self):
        frame = pd.DataFrame([record(player=str(i), minutes=500 + i * 100) for i in range(10)])
        _, normalized, contract = transform(frame)
        frame['Pos'] = 'fabricated-position'
        reconstructed = apply_contract(frame, contract)
        np.testing.assert_allclose(reconstructed, normalized[FEATURES].to_numpy(), atol=1e-12)
        np.testing.assert_allclose(normalized.mean(), 0, atol=1e-12)

    def test_selection_prefers_simpler_eligible_k(self):
        scores = pd.DataFrame([dict(algorithm='KMeans', k=k, silhouette=s, smallest_cluster_fraction=f)
                               for k, s, f in [(3, 0.25, 0.1), (4, 0.255, 0.1), (5, 0.4, 0.01)]])
        self.assertEqual(choose_k(scores), 3)


if __name__ == '__main__':
    unittest.main()
