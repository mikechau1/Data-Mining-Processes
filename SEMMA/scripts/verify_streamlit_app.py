"""Exercise the local Streamlit form and save UI interaction evidence."""
from pathlib import Path
from datetime import datetime,timezone
import json
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[1]
def main():
    at=AppTest.from_file(str(ROOT/'deployment/app.py'),default_timeout=60).run()
    if at.exception: raise RuntimeError(str(at.exception))
    at.button[0].click().run()
    if at.exception or len(at.metric)!=1: raise RuntimeError('Form submission did not produce one probability metric.')
    value=at.metric[0].value
    if not value.endswith('%'): raise RuntimeError('Probability display format unexpected.')
    record={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'tool':'streamlit.testing.v1.AppTest','initial_exceptions':0,'post_submit_exceptions':len(at.exception),'submitted_form':True,'probability_displayed':value,'browser_visual_review':'not performed','public_deployment':'not performed'}
    out=ROOT/'artifacts/verification/deployment_app_test.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8');print(json.dumps(record,indent=2))
if __name__=='__main__':main()
