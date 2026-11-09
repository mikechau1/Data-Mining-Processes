"""Validate project reorganization without retraining or overwriting saved notebooks."""
import ast
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from unittest.mock import patch
from urllib.parse import unquote

import nbformat

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    frozen=json.loads((ROOT/'artifacts/phase04/frozen_selection.json').read_text())
    lock=json.loads((ROOT/'artifacts/phase05/evaluation_lock.json').read_text())['identity']
    assert sha(ROOT/'models/frozen_model.joblib')==frozen['model_sha256']==lock['model_sha256']
    assert sha(ROOT/'artifacts/phase03/feature_contract.json')==frozen['contract_sha256']
    assert sha(ROOT/'artifacts/phase04/frozen_selection.json')==lock['frozen_selection_sha256']
    summary=json.loads((ROOT/'artifacts/phase05/summary.json').read_text())
    for name,fingerprint in summary['artifact_sha256'].items():
        assert sha(ROOT/'artifacts/phase05'/name)==fingerprint
    for folder in ('src','scripts','tests','deployment'):
        for p in (ROOT/folder).glob('*.py'):
            ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    # Simulate all six builders in memory, feeding generated prerequisites forward.
    # Existing executed notebooks and their outputs are never overwritten here.
    generated={}
    original_read=Path.read_text
    def capture_write(path,content,*args,**kwargs):
        generated[path.resolve()]=content
        return len(content)
    def source_read(path,*args,**kwargs):
        if path.resolve() in generated:
            return generated[path.resolve()]
        return original_read(path,*args,**kwargs)
    with patch.object(Path,'write_text',capture_write),patch.object(Path,'read_text',source_read),contextlib.redirect_stdout(io.StringIO()):
        for builder in sorted((ROOT/'scripts').glob('build_phase*_notebook.py')):
            runpy.run_path(str(builder),run_name='__main__')
    assert len(generated)==6
    for path,content in generated.items():
        notebook=nbformat.reads(content,as_version=4)
        nbformat.validate(notebook)
        for c in notebook.cells:
            if c.cell_type=='code':
                ast.parse(c.source,filename=path.name)
    for path in (ROOT/'notebooks').glob('*.ipynb'):
        nbformat.validate(nbformat.read(path,as_version=4))
    broken=[]
    for path in ROOT.rglob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
            target=unquote(target.strip('<>')).split('#')[0]
            if not target or re.match(r'^\w+://',target):
                continue
            if not (path.parent/target).exists():
                broken.append((str(path.relative_to(ROOT)),target))
    assert not broken, f'Broken documentation links: {broken}'
    result=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(ROOT/'tests'),'-p','test_*.py','-v'],
                          cwd=ROOT.parent,capture_output=True,text=True,encoding='utf-8',errors='replace')
    print(result.stdout+result.stderr)
    assert result.returncode==0, 'Behavioral tests failed.'
    out=ROOT/'artifacts/maintenance'
    out.mkdir(parents=True,exist_ok=True)
    (out/'structure_tests.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
    evidence=dict(frozen_model_and_evaluation_hashes='unchanged',python_sources='syntax valid',
                  notebook_builders_checked=len(generated),saved_notebooks='schema valid; outputs retained',
                  markdown_links='all local targets exist',behavioral_tests='passed',
                  model_retrained=False,final_test_reselected=False)
    (out/'structure_verification.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':
    main()
