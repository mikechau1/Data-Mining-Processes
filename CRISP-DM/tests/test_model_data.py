"""Independent metric arithmetic and train-only preprocessing behavior checks."""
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
from model_data import estimator, metrics, load_partition


class ModelingTests(unittest.TestCase):
    def test_metric_arithmetic(self):
        result = metrics(np.array([1, 0]), np.array([0.8, 0.2]))
        self.assertAlmostEqual(result['log_loss'], -math.log(0.8))
        self.assertAlmostEqual(result['brier'], 0.04)
        self.assertEqual(result['accuracy'], 1)
        self.assertEqual(result['auc'], 1)

    def test_preprocessing_does_not_learn_from_prediction_rows(self):
        X = np.array([[0,np.nan], [2,2], [4,4], [6,6]], dtype=float)
        model = estimator(dict(family='logistic', C=0.1)).fit(X, np.array([0,0,1,1]))
        np.testing.assert_allclose(model['impute'].statistics_, [3,4])
        np.testing.assert_allclose(model['scale'].mean_, [3,4])
        model.predict_proba([[10000,np.nan], [-10000,10000]])
        np.testing.assert_allclose(model['impute'].statistics_, [3,4])
        np.testing.assert_allclose(model['scale'].mean_, [3,4])

    def test_final_test_reader_is_rejected(self):
        with self.assertRaises(ValueError):
            load_partition('test', {})


if __name__ == '__main__':
    unittest.main()
