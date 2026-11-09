"""Behavioral leakage tests with independently checkable miniature histories."""
from pathlib import Path
import sys

# Direct script execution and unittest discovery both find the project modules.
# Standalone notebook cells use their already-defined functions instead.
if '__file__' in globals():
    _project_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(_project_root / 'src'))
    sys.path.insert(0, str(_project_root / 'deployment'))

from copy import deepcopy
import unittest
from prepare_data import engineer, FEATURES


def game(i, day, hp, ap, season=2020):
    return dict(game_id=str(i), date=day, season=season, home='A', away='B',
                home_points=hp, away_points=ap, target=int(hp > ap))


class HistoryTests(unittest.TestCase):
    def test_hand_computed_history_and_season_reset(self):
        games = [game(1, '2020-01-01', 110, 100), game(2, '2020-01-03', 90, 100),
                 game(3, '2020-01-04', 120, 100), game(4, '2021-01-01', 110, 100, 2021)]
        rows = engineer(games, games)
        self.assertEqual(rows[1]['win_rate_diff_5'], 1)
        self.assertEqual(rows[1]['points_for_diff_5'], 10)
        self.assertEqual(rows[1]['margin_diff_5'], 20)
        self.assertEqual(rows[1]['home_rest_days_capped14'], 1)
        self.assertEqual(rows[2]['win_rate_diff_5'], 0)
        self.assertEqual(rows[2]['home_back_to_back'], 1)
        self.assertEqual(rows[3]['home_no_history'], 1)
        self.assertIsNone(rows[3]['home_rest_days_capped14'])

    def test_current_and_future_results_cannot_change_current_features(self):
        games = [game(1, '2020-01-01', 110, 100), game(2, '2020-01-02', 90, 100),
                 game(3, '2020-01-03', 120, 100)]
        original = engineer(games, games)
        altered = deepcopy(games)
        for g in altered[1:]:
            g.update(home_points=200, away_points=50, target=1)
        changed = engineer(altered, altered)
        for feature in FEATURES:
            self.assertEqual(original[1][feature], changed[1][feature])
        self.assertNotEqual(original[2]['win_rate_diff_5'], changed[2]['win_rate_diff_5'])
        truncated = engineer(games[:2], games[:2])
        self.assertEqual(original[:2], truncated)

    def test_same_day_order_has_no_effect(self):
        # Deliberately impossible same-team same-day schedule tests atomicity.
        games = [game(1, '2020-01-01', 110, 100), game(2, '2020-01-01', 80, 100), game(3, '2020-01-02', 90, 100)]
        rows = engineer(games, games)
        for f in FEATURES:
            self.assertEqual(rows[0][f], rows[1][f])
        self.assertEqual(rows, engineer(list(reversed(games)), list(reversed(games))))

    def test_quarantine_gap_keeps_schedule_rest(self):
        games = [game(1, '2020-01-01', 110, 100), game(3, '2020-01-04', 90, 100)]
        schedule = [games[0], game(2, '2020-01-03', 80, 90), games[1]]
        row = engineer(games, schedule)[1]
        self.assertEqual(row['home_history_gap_count'], 1)
        self.assertEqual(row['home_rest_days_capped14'], 0)
        self.assertEqual(row['home_source_max_date'], '2020-01-01')
        self.assertEqual(row['home_schedule_max_date'], '2020-01-03')


if __name__ == '__main__':
    unittest.main()
