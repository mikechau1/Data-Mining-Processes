"""Build a standalone Explore notebook with Sample prerequisites."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]


def md(text):
    return dict(cell_type='markdown',metadata={},source=text.splitlines(keepends=True))


def code(text):
    return dict(cell_type='code',metadata={},source=text.splitlines(keepends=True),execution_count=None,outputs=[])


sample=json.loads((root/'notebooks/01_sample.ipynb').read_text(encoding='utf-8'))
prerequisites=[''.join(c['source']) for c in sample['cells'] if c['cell_type']=='code'][:3]
explore=(root/'src/explore_data.py').read_text(encoding='utf-8').split("if __name__=='__main__':")[0]
explore=explore.replace('ROOT=Path(__file__).resolve().parents[1]','# ROOT set by prerequisite setup')
execute="""if missing:
    print('Explore NOT EXECUTED: upload official files and run all cells from the beginning.')
else:
    exploration=run(ROOT)
    from IPython.display import Image, display
    for name in ['02_training_exploration.png','02_training_correlations.png']:
        display(Image(filename=str(ROOT/'figures'/name)))
"""
cells=[md('# SEMMA — Explore: F1 Next-Lap Pit Prediction\n\nThis notebook recreates/verifies Sample prerequisites and explores only the frozen training partition. Upload the three selected official CSVs to `SEMMA/data/raw/` (or `/content/SEMMA/data/raw/` in Colab) before running all cells. No classifier is fitted and no labeled-assessment target relationships are explored.')]
for title,source in zip(['Source/runtime check','Sample implementation','Verify/freeze partitions'],prerequisites):
    cells.extend([md('## '+title),code(source)])
cells.extend([md('## Training-only exploration implementation'),code(explore),md('## Execute and inspect figures'),code(execute),
              md((root/'reports/02_explore.md').read_text(encoding='utf-8')),
              md('## Review handoff\n\nVerify source provenance, actual range checks and synthetic identity diagnostics manually. Continue to Modify with an explicit prediction-time whitelist. Actual Claude/GPT-5 critiques/revisions and clean Colab verification remain pending.')])
notebook=dict(cells=cells,metadata=dict(kernelspec=dict(display_name='Python 3',language='python',name='python3'),language_info=dict(name='python'),colab=dict(provenance=[])),nbformat=4,nbformat_minor=4)
path=root/'notebooks/02_explore.ipynb'
path.write_text(json.dumps(notebook,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('Built',path.name)
