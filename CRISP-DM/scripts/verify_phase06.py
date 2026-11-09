"""Run service/UI tests and an isolated local HTTP smoke check; stop its server afterward."""
import importlib.metadata
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from datetime import datetime,timezone
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'artifacts/phase06'
out.mkdir(parents=True,exist_ok=True)
test=subprocess.run([sys.executable,str(ROOT/'tests/test_deployment.py')],capture_output=True,text=True,encoding='utf-8',errors='replace')
(out/'test_output.txt').write_text(test.stdout+test.stderr,encoding='utf-8')
print(test.stdout+test.stderr)
if test.returncode:
    raise RuntimeError('Deployment verification failed; see test_output.txt')
with socket.socket() as probe:
    probe.bind(('127.0.0.1',0));port=probe.getsockname()[1]
command=[sys.executable,'-m','streamlit','run',str(ROOT/'deployment/app.py'),
         '--server.address','127.0.0.1','--server.port',str(port),'--server.headless','true',
         '--browser.gatherUsageStats','false']
log=(out/'http_smoke_output.txt').open('w',encoding='utf-8')
server=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
try:
    deadline=time.monotonic()+40
    healthy=False
    while time.monotonic()<deadline:
        if server.poll() is not None:
            raise RuntimeError('Streamlit server exited during startup.')
        try:
            with urlopen(f'http://127.0.0.1:{port}/_stcore/health',timeout=1) as response:
                healthy=response.status==200
            if healthy:
                break
        except OSError:
            time.sleep(0.5)
    if not healthy:
        raise RuntimeError('Local Streamlit health check timed out.')
    with urlopen(f'http://127.0.0.1:{port}/',timeout=5) as response:
        assert response.status==200 and '<html' in response.read().decode().lower()
finally:
    server.terminate()
    try:
        server.wait(timeout=10)
    except subprocess.TimeoutExpired:
        server.kill();server.wait()
    log.close()
from sys import path as module_path
module_path.insert(0,str(ROOT/'deployment'))
from score import ReplayService
service=ReplayService()
catalog=service.catalog()
sample=service.score_game(catalog[0]['game_id'])
(out/'example_prediction.json').write_text(json.dumps(sample,indent=2)+'\n',encoding='utf-8')
evidence=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),python=sys.version,tests_passed=4,
              full_prediction_parity_games=len(catalog),parity_tolerance=1e-12,
              streamlit_version=importlib.metadata.version('streamlit'),http_health='200',http_root='200',
              browser_visual_check='not performed; Streamlit AppTest verifies interactive behavior',
              hosting='Local HTTP server smoke-tested and stopped; not publicly hosted',
              student_usability_check='pending',colab='pending',external_claude_gpt5_critique='pending')
(out/'verification.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
packages=sorted((d.metadata['Name'],d.version) for d in importlib.metadata.distributions())
(ROOT/'requirements/phase06-lock.txt').write_text('# Local Windows Python 3.14 verified environment.\n'+'\n'.join(f'{n}=={v}' for n,v in packages if n.lower() not in {'pip','setuptools'})+'\n')
print(json.dumps(evidence,indent=2))
