"""Version the pre-model grouping correction prompted by Modify's duplicate audit."""
from pathlib import Path
from datetime import datetime,timezone
import json,shutil
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import sample_data

def main():
    sample_dir=ROOT/'artifacts/sample'; old=sample_dir/'sampling_contract.json'
    backup=sample_dir/'revisions/full_feature_grouping_v1'
    if old.exists():
        if not backup.exists():
            saved=json.loads(old.read_text()); backup.mkdir(parents=True)
            for relative in ['artifacts/sample/sampling_contract.json',*saved['output_sha256'].keys(),
                             'data/processed/train.csv','data/processed/validation.csv','data/processed/assessment.csv']:
                source=ROOT/relative
                if source.exists():
                    dest=backup/relative; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(source,dest)
        else:
            interrupted=sample_dir/'revisions/interrupted_contract.json'
            if not interrupted.exists(): shutil.copy2(old,interrupted)
        old.unlink()
    elif not backup.exists():
        raise FileNotFoundError('Neither original contract nor its revision backup exists.')
    (backup/'revision_note.md').write_text(
      '# Sampling protocol revision v1 → v2\n\n'
      'Before any model was fitted or assessment outcomes were summarized, Modify audited the final seven-feature representation and found 995 exact predictor groups crossing the original full-feature partitions. Because excluded source fields can differ while model inputs are identical, the original grouping key did not protect against representation-level leakage. The partition protocol was revised to group rows by the approved predictor vector using vectorized pandas row hashing (pandas version recorded in the contract). Original contract, manifest, profiles and split CSVs are retained in this directory. The revised partition labels are stratified for allocation only; assessment outcomes remain reserved for the later one-time Assess stage.\n',encoding='utf-8')
    revised=sample_data.run(ROOT)
    note={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'trigger':'995 reduced-feature exact duplicate groups crossed the original splits','action':'Repartitioned using the frozen seven-feature representation before any model fitting or assessment metric computation.','old_contract_backup':str(backup.relative_to(ROOT)),'new_sampling_contract_sha256':sample_data.sha(ROOT/'artifacts/sample/sampling_contract.json'),'assessment_outcomes_opened':False}
    modify=ROOT/'artifacts/modify'; modify.mkdir(parents=True,exist_ok=True)
    (modify/'partition_revision.json').write_text(json.dumps(note,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(note,indent=2))
if __name__=='__main__': main()
