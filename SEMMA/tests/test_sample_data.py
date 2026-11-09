"""Synthetic fixtures test sampling mechanics; these are not F1 findings."""
from pathlib import Path
import sys
if '__file__' in globals():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import tempfile
import contextlib
import io
import unittest
import pandas as pd
from sample_data import validate_files,make_partitions,feature_groups,run


def fixture():
    rows=[]
    for group in range(60):
        for repeat in range(2):
            rows.append(dict(id=str(len(rows)),Driver='A' if group%2 else 'B',LapNumber=group,TyreLife=group%12,PitNextLap=group%2))
    train=pd.DataFrame(rows)
    test=train.drop(columns='PitNextLap').iloc[:8].copy()
    test['id']=[str(1000+i) for i in range(len(test))]
    submission=pd.DataFrame({'id':test['id'],'PitNextLap':0.5})
    return train,test,submission


class SamplingTests(unittest.TestCase):
    def test_partitions_are_reproducible_complete_and_group_disjoint(self):
        train,test,submission=fixture()
        features=validate_files(train,test,submission)
        a=make_partitions(train,features);b=make_partitions(train,features)
        pd.testing.assert_frame_equal(a,b)
        self.assertEqual(len(a),len(train))
        self.assertEqual(a['id'].nunique(),len(train))
        self.assertEqual(a.groupby('feature_group')['split'].nunique().max(),1)
        self.assertEqual(set(a['split']),{'train','validation','assessment'})

    def test_ids_and_labels_do_not_define_feature_groups(self):
        train,_,_=fixture()
        features=[c for c in train if c not in ('id','PitNextLap')]
        groups=feature_groups(train,features)
        changed=train.copy();changed['id']='different';changed['PitNextLap']=1-train['PitNextLap']
        self.assertEqual(groups.tolist(),feature_groups(changed,features).tolist())

    def test_reject_invalid_source_contracts(self):
        train,test,submission=fixture()
        for error in ('label','id','test_label','submission_order'):
            a,b,c=train.copy(),test.copy(),submission.copy()
            if error=='label': a.loc[0,'PitNextLap']=2
            elif error=='id': a.loc[1,'id']=a.loc[0,'id']
            elif error=='test_label': b['PitNextLap']=0
            else: c=c.iloc[::-1]
            with self.assertRaises(ValueError): validate_files(a,b,c)

    def test_missing_files_fail_without_fabricating_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError): run(Path(folder))
            self.assertFalse((Path(folder)/'artifacts').exists())

    def test_source_change_is_rejected_after_freeze(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);raw=root/'data/raw';raw.mkdir(parents=True)
            for name,frame in zip(['train.csv','test.csv','sample_submission.csv'],fixture()):
                frame.to_csv(raw/name,index=False)
            with contextlib.redirect_stdout(io.StringIO()):
                run(root)
            with (raw/'train.csv').open('a') as f: f.write('\n')
            with self.assertRaises(ValueError): run(root)


if __name__=='__main__':
    unittest.main(verbosity=2)
