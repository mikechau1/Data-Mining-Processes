from pathlib import Path
import sys,unittest
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'deployment'))
from score import score_rows,FEATURES

class ScoringTests(unittest.TestCase):
    def valid(self): return pd.DataFrame([dict(Compound='MEDIUM',LapNumber=20,Stint=1,TyreLife=10,Position=10,RaceProgress=.5,**{'LapTime (s)':90.0})])
    def test_score_in_probability_range_and_reproducible(self):
        a=score_rows(self.valid());b=score_rows(self.valid())
        p=a.loc[0,'p_pit_next_lap'];self.assertGreaterEqual(p,0);self.assertLessEqual(p,1);self.assertEqual(p,b.loc[0,'p_pit_next_lap'])
    def test_missing_feature_rejected(self):
        with self.assertRaisesRegex(ValueError,'Missing required'): score_rows(self.valid().drop(columns='Compound'))
    def test_invalid_range_rejected(self):
        x=self.valid();x.loc[0,'RaceProgress']=1.2
        with self.assertRaisesRegex(ValueError,'outside'): score_rows(x)
    def test_unrecognized_compound_rejected(self):
        x=self.valid();x.loc[0,'Compound']='UNKNOWN'
        with self.assertRaisesRegex(ValueError,'Compound'): score_rows(x)
if __name__=='__main__':unittest.main(verbosity=2)
