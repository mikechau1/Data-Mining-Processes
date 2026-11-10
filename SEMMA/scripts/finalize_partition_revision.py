"""Record successful completion of the already-built v2 partitions."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    contract=ROOT/'artifacts/sample/sampling_contract.json'
    backup=ROOT/'artifacts/sample/revisions/full_feature_grouping_v1'
    if not contract.exists() or not backup.exists(): raise RuntimeError('Required v1 backup or v2 contract missing.')
    result={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'trigger':'Modify found 995 reduced-feature exact duplicate groups crossing the original v1 partitions.','action':'Regenerated deterministic partitions using StratifiedGroupKFold grouped on the frozen seven-feature representation before model fitting or assessment metrics.','old_contract_backup':backup.relative_to(ROOT).as_posix(),'new_sampling_contract_sha256':sha(contract),'assessment_metrics_opened':False}
    out=ROOT/'artifacts/modify'; out.mkdir(parents=True,exist_ok=True)
    (out/'partition_revision.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
