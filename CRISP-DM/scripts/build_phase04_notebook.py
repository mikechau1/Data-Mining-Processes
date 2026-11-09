"""Build a standalone Phase 4 notebook, including prior-phase prerequisites."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def md(text):
    return dict(cell_type='markdown', metadata={}, source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code', metadata={}, source=text.splitlines(keepends=True), execution_count=None, outputs=[])


phase03 = json.loads((root / 'notebooks/03_data_preparation.ipynb').read_text(encoding='utf-8'))
prerequisites = [''.join(c['source']) for c in phase03['cells'] if c['cell_type'] == 'code'][:3]
modeling = (root / 'src/model_data.py').read_text(encoding='utf-8').replace('ROOT = Path(__file__).resolve().parents[1]', '# ROOT set by acquisition cell').replace("if __name__ == '__main__':\n    run()", 'frozen = run()')
tests = (root / 'tests/test_model_data.py').read_text(encoding='utf-8').replace('from model_data import estimator, metrics, load_partition', '# functions defined in modeling cell').replace("if __name__ == '__main__':\n    unittest.main()", "suite = unittest.defaultTestLoader.loadTestsFromTestCase(ModelingTests)\nresult = unittest.TextTestRunner(verbosity=2).run(suite)\nassert result.wasSuccessful(), 'Modeling verification failed'")
plots = (root / 'src/plot_phase04.py').read_text(encoding='utf-8').replace('ROOT = Path(__file__).resolve().parents[1]', '# ROOT set by acquisition cell').replace("if __name__ == '__main__':\n    plot()", "figure_path = plot()\nfrom IPython.display import Image, display\ndisplay(Image(filename=str(figure_path)))")
report = (root / 'reports/04_modeling.md').read_text(encoding='utf-8')
cells = [md('# CRISP-DM Phase 4 — Modeling\n\nRun all cells from a clean runtime. This notebook recreates the selected source, audit and features before chronological modeling. It never evaluates final-test performance. Standard Colab provides NumPy, scikit-learn, Matplotlib, joblib and threadpoolctl; versions are recorded in the frozen metadata. The reported results describe the locally verified environment; numerical variation across package versions is possible.')]
for title, source in zip(['Acquire fingerprinted source', 'Recreate Phase 2 audit and splits', 'Recreate strictly historical features'], prerequisites):
    cells.extend([md('## ' + title), code(source)])
cells.extend([md('## Chronological search and pre-test model freeze'), code(modeling),
              md('## Independent metric and preprocessing tests'), code(tests),
              md('## Validation-only diagnostics'), code(plots), md(report),
              md('## Student verification and external critique\n\nRun all cells yourself in clean Colab. Verify a metric example, fold boundaries, fitting scope and saved-model predictions. Obtain two genuine Claude/GPT-5 review/revision rounds and preserve exact evidence. Local automated execution is distinct from those requirements. The final test remains reserved for Phase 5.')])
notebook = dict(cells=cells, metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3'), language_info=dict(name='python'), colab=dict(provenance=[])), nbformat=4, nbformat_minor=4)
path = root / 'notebooks/04_modeling.ipynb'
path.write_text(json.dumps(notebook, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
print('Built', path.name)
