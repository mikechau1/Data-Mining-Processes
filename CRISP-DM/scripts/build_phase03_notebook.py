"""Build the self-contained Phase 3 notebook with acquisition and tests."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def md(text):
    return dict(cell_type='markdown', metadata={}, source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code', metadata={}, source=text.splitlines(keepends=True), execution_count=None, outputs=[])


phase02 = json.loads((root / 'notebooks/02_data_understanding.ipynb').read_text(encoding='utf-8'))
prerequisites = [''.join(c['source']) for c in phase02['cells'] if c['cell_type'] == 'code'][:2]
preparation = (root / 'src/prepare_data.py').read_text(encoding='utf-8').replace('ROOT = Path(__file__).resolve().parents[1]', '# ROOT set by acquisition cell').replace("if __name__ == '__main__':\n    run()", 'contract = run()')
tests = (root / 'tests/test_prepare_data.py').read_text(encoding='utf-8').replace('from prepare_data import engineer, FEATURES', '# engineer and FEATURES defined above').replace("if __name__ == '__main__':\n    unittest.main()", "suite = unittest.defaultTestLoader.loadTestsFromTestCase(HistoryTests)\nresult = unittest.TextTestRunner(verbosity=2).run(suite)\nassert result.wasSuccessful(), 'Temporal behavior test failed'")
report = (root / 'reports/03_data_preparation.md').read_text(encoding='utf-8')
cells = [md('# CRISP-DM Phase 3 — Data Preparation\n\nRun all cells in order from a clean runtime. This notebook is standalone: it acquires the exact Phase 2 snapshot, regenerates its audit/split manifests, constructs historical features, and runs behavioral tests. It fits no model or learned preprocessing. The protected final-test outcomes are not explored.'),
         md('## 1. Acquire the fingerprinted source'), code(prerequisites[0]),
         md('## 2. Recreate Phase 2 prerequisites\n\nThe exact source hash is required; the established chronological partition rules are unchanged.'), code(prerequisites[1]),
         md('## 3. Construct prior-date features\n\nPredict all games for a date before updating any histories for that date.'), code(preparation),
         md('## 4. Test temporal behavior\n\nSynthetic fixtures independently verify arithmetic, future-result immunity, same-day isolation, season reset, and schedule gaps.'), code(tests),
         md(report), md('## Student and external review\n\nRun this notebook yourself in clean Colab and inspect a historical team feature by hand. Save actual Claude/GPT-5 critique responses, exact reviewed versions and revisions. Agent-run tests are separate from student verification. Both external review cycles and Colab execution remain pending.')]
notebook = dict(cells=cells, metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3'), language_info=dict(name='python'), colab=dict(provenance=[])), nbformat=4, nbformat_minor=4)
path = root / 'notebooks/03_data_preparation.ipynb'
path.write_text(json.dumps(notebook, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
print('Built', path.name)
