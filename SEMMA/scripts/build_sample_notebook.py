"""Build a Colab-ready Sample notebook with explicit data-access status."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]


def md(text):
    return dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),execution_count=None,outputs=[])


setup="""from pathlib import Path
import json
import importlib.metadata

ROOT=Path.cwd() if Path.cwd().name=='SEMMA' else Path.cwd()/'SEMMA'
required=['train.csv','test.csv','sample_submission.csv']
missing=[name for name in required if not (ROOT/'data/raw'/name).is_file()]
print('Project root:',ROOT)
print('Required official files missing:',missing)
print('No credentials are requested or printed.')
for package in ['pandas','numpy','scikit-learn']:
    print(package,importlib.metadata.version(package))
"""
source=(root/'src/sample_data.py').read_text(encoding='utf-8').split("if __name__=='__main__':")[0]
source=source.replace('ROOT=Path(__file__).resolve().parents[1]','# ROOT set in setup cell')
sampling="""if missing:
    sample_status={'official_sampling':'not_executed','reason':'Official CSV files unavailable','missing':missing}
    print(json.dumps(sample_status,indent=2))
    print('Download from the official competition page, place files in SEMMA/data/raw, and rerun all cells.')
else:
    sample_result=run(ROOT)
    sample_status={'official_sampling':'executed','partition_rows':sample_result['partition_rows']}
    print(json.dumps(sample_status,indent=2))
"""
tests=(root/'tests/test_sample_data.py').read_text(encoding='utf-8').split("if __name__=='__main__':")[0]
tests=tests.replace('from sample_data import validate_files,make_partitions,feature_groups,run','# functions defined in the sampling implementation cell')
tests+="\nprint('SYNTHETIC UNIT TESTS ONLY: these fixtures are not the selected F1 dataset.')\nsuite=unittest.defaultTestLoader.loadTestsFromTestCase(SamplingTests)\nresult=unittest.TextTestRunner(verbosity=2).run(suite)\nassert result.wasSuccessful()\n"
cells=[md('# SEMMA — F1 Next-Lap Pit Prediction: Sample\n\nThis notebook contains the initial Sample design, official-file validator and partition code. **Source availability is checked explicitly below.** The data-dependent cell explicitly skips sampling when files are absent. Synthetic fixtures test code mechanics only; they are not F1 analysis or model results.\n\nIn Colab, obtain the official Kaggle files through your authorized account and place them in `/content/SEMMA/data/raw/`. Do not include tokens in submitted notebooks. Standard Colab supplies pandas, NumPy and scikit-learn; install compatible packages if imports are unavailable.'),
       md('## Source access and runtime status'),code(setup),md('## Validated sampling implementation'),code(source),
       md('## Run only on official files'),code(sampling),md('## Independent synthetic behavioral checks'),code(tests),
       md((root/'reports/01_sample.md').read_text(encoding='utf-8')),
       md('## Next steps\n\nAfter actual source acquisition, inspect the real schema and sampling assumptions, freeze partitions before feature EDA, and continue to Explore. Student verification, clean Colab execution and genuine Claude/GPT-5 critique/revision evidence remain pending.')]
notebook=dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3'),language_info=dict(name='python'),colab=dict(provenance=[])),nbformat=4,nbformat_minor=4)
path=root/'notebooks/01_sample.ipynb'
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text(json.dumps(notebook,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('Built',path.name)
