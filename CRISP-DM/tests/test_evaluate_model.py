"""Independent arithmetic and grouped-resampling tests for final evaluation."""
from pathlib import Path
import sys

# Direct script execution and unittest discovery both find the project modules.
# Standalone notebook cells use their already-defined functions instead.
if '__file__' in globals():
    _project_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(_project_root / 'src'))
    sys.path.insert(0, str(_project_root / 'deployment'))

import math
import unittest
import numpy as np
from evaluate_model import per_game_loss, week_bootstrap, calibration_rows, assess


class EvaluationTests(unittest.TestCase):
    def test_loss_orientation(self):
        loss=per_game_loss(np.array([1,0]),np.array([0.8,0.2]))
        np.testing.assert_allclose(loss,[-math.log(0.8)]*2)
        self.assertAlmostEqual(assess(np.array([1,0]),np.array([0.8,0.2]))['brier'],0.04)

    def test_week_clusters_resample_whole_groups_and_weight_games(self):
        dates=['2022-01-03','2022-01-04','2022-01-10']
        result=week_bootstrap(dates,np.array([1.,1.,4.]),draws=2000,seed=42)
        self.assertEqual(result['weeks'],2)
        self.assertEqual(result['mean_loss_reduction'],2)
        self.assertEqual(result['lower95'],1)
        self.assertEqual(result['upper95'],4)
        self.assertEqual(result,week_bootstrap(dates,np.array([1.,1.,4.]),2000,42))

    def test_bins_include_endpoints_and_empty_bins(self):
        bins=calibration_rows(np.array([0,1,1]),np.array([0.,0.5,1.]))
        self.assertEqual(sum(r['games'] for r in bins),3)
        self.assertEqual(bins[0]['games'],1)
        self.assertEqual(bins[5]['games'],1)
        self.assertEqual(bins[9]['games'],1)
        self.assertIsNone(bins[1]['observed_home_win_rate'])


if __name__ == '__main__':
    unittest.main()
