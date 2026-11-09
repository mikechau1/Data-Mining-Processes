"""Frozen scoring parity, input checks, integrity rejection, and UI interaction tests."""
from pathlib import Path
import sys

# Direct script execution and unittest discovery both find the project modules.
# Standalone notebook cells use their already-defined functions instead.
if '__file__' in globals():
    _project_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(_project_root / 'src'))
    sys.path.insert(0, str(_project_root / 'deployment'))

import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np
from score import ReplayService, ROOT
from streamlit.testing.v1 import AppTest


class DeploymentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service=ReplayService()

    def test_all_supported_predictions_match_locked_evaluation(self):
        with (ROOT/'artifacts/phase05/test_predictions.csv').open(newline='') as f:
            expected=list(csv.DictReader(f))
        actual=self.service.score_games([r['game_id'] for r in expected])
        np.testing.assert_allclose([r['home_win_probability'] for r in actual],
                                   [float(r['probability']) for r in expected],rtol=0,atol=1e-12)
        for r in actual:
            self.assertAlmostEqual(r['home_win_probability']+r['away_win_probability'],1)
            self.assertLess(r['information_available_through'],r['game_date'])
            self.assertNotIn('target',r)

    def test_invalid_and_unsupported_inputs(self):
        for game_id in ['abc','22100001','9999999999',None]:
            with self.assertRaises(ValueError):
                self.service.score_game(game_id)
        with self.assertRaises(ValueError):
            self.service.score_games([])
        for args in [('2026-11-09','A','B'),('invalid','A','B'),('2021-10-19','A','A')]:
            with self.assertRaises(ValueError):
                self.service.find_matchup(*args)
        r=self.service.catalog()[0]
        self.assertEqual(self.service.find_matchup(r['date'],r['home_team_id'],r['away_team_id']),r['game_id'])

    def test_tampered_model_is_rejected_before_loading(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for name in ['artifacts/phase04/frozen_selection.json','artifacts/phase05/evaluation_lock.json']:
                destination=root/name;destination.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/name,destination)
            (root/'models').mkdir()
            (root/'models/frozen_model.joblib').write_bytes(b'not the frozen model')
            with self.assertRaisesRegex(ValueError,'model fingerprint'):
                ReplayService(root=root)

    def test_streamlit_date_matchup_and_result_reveal(self):
        app=AppTest.from_file(str(ROOT/'deployment/app.py'),default_timeout=30).run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.metric),2)
        self.assertFalse(any('team won' in r.value for r in app.markdown))
        app.checkbox[0].check().run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(any('team won' in r.value for r in app.markdown))
        last_date=max(r['date'] for r in self.service.catalog())
        app.selectbox[0].set_value(last_date).run()
        self.assertEqual(len(app.exception),0)
        game_id=app.selectbox[1].value
        expected=self.service.score_game(game_id)
        self.assertEqual(app.metric[0].value,f"{expected['home_win_probability']:.1%}")
        self.assertEqual(app.metric[1].value,f"{expected['away_win_probability']:.1%}")
        self.assertFalse(app.checkbox[0].value)


if __name__=='__main__':
    unittest.main(verbosity=2)
