from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from model_data import run as run_model
from modify_data import run as run_modify

class ExperimentLockTests(unittest.TestCase):
    def test_model_cannot_be_refit_after_assessment(self):
        with self.assertRaisesRegex(RuntimeError,'already been opened'):
            run_model()
    def test_features_cannot_be_modified_after_model_selection(self):
        with self.assertRaisesRegex(RuntimeError,'already frozen'):
            run_modify()
if __name__=='__main__':unittest.main(verbosity=2)
