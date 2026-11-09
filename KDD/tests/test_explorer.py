from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from explorer import Explorer


class ExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.explorer = Explorer()

    def test_assignments_reproduce_saved_clustering(self):
        saved = pd.read_csv(ROOT / 'artifacts/mining/assignments.csv')
        pd.testing.assert_frame_equal(saved[['Year', 'Player']], self.explorer.cohort[['Year', 'Player']])
        np.testing.assert_array_equal(saved['cluster'], self.explorer.labels)

    def test_similarity_excludes_same_name_and_orders_distances(self):
        result = self.explorer.query('Michael Jordan', 1996)
        self.assertEqual(len(result['neighbors']), 5)
        names = [x['Player'] for x in result['neighbors']]
        self.assertNotIn('Michael Jordan', names)
        self.assertEqual(len(set(names)), 5)
        distances = [x['distance'] for x in result['neighbors']]
        self.assertEqual(distances, sorted(distances))
        self.assertTrue(all(np.isfinite(distances)))

    def test_unsupported_player_season_and_limits(self):
        for player, year, limit in [('Missing Player', 2000, 5), ('Michael Jordan', 2026, 5), ('Michael Jordan', 1996, 100)]:
            with self.assertRaises(ValueError):
                self.explorer.query(player, year, limit)

    def test_streamlit_player_and_season_selection(self):
        app = AppTest.from_file(str(ROOT / 'app.py')).run(timeout=30)
        self.assertFalse(app.exception)
        app.selectbox[0].select('Michael Jordan').run(timeout=30)
        app.selectbox[1].select(1996).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertIn('Michael Jordan', app.selectbox[0].value)
        self.assertEqual(app.selectbox[1].value, 1996)
        self.assertEqual(len(app.dataframe[0].value), 5)


if __name__ == '__main__':
    unittest.main()
