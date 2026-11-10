"""Combine phase notebooks into one presentation notebook per methodology.

Saved outputs are carried forward for screen sharing. Code-cell execution counts
are reset because source notebooks were executed in separate phase sessions;
this script does not claim that a combined run was executed end to end.
"""
from __future__ import annotations
from copy import deepcopy
from pathlib import Path
import json
import re
import warnings
import nbformat

ROOT=Path(__file__).resolve().parents[1]

PROJECTS={
 'CRISP-DM':{
  'output':'CRISP-DM/notebooks/video_walkthrough.ipynb',
  'title':'CRISP-DM NBA Game Winner Prediction',
  'runtime':'About 15–20 minutes',
  'sections':[
   ('Business Understanding','State the analyst use case, success criteria, scope and why a probability—not a guaranteed winner—is the useful output.'),
   ('Data Understanding','Show the selected NBA source, audits, training-only exploration and what the historical data cannot tell us.'),
   ('Data Preparation','Explain the pregame cutoff, history construction and leakage checks before discussing model scores.'),
   ('Modeling','Compare the baseline and candidate pipelines; show how chronological validation selected the frozen model.'),
   ('Evaluation','Present the locked final test results and uncertainty. Make clear that the final test was not used to tune.'),
   ('Deployment','Demonstrate the local historical matchup scorer, its supported inputs and its limits for current NBA games.'),
  ],
  'sources':[f'CRISP-DM/notebooks/{n}' for n in ['01_business_understanding.ipynb','02_data_understanding.ipynb','03_data_preparation.ipynb','04_modeling.ipynb','05_evaluation.ipynb','06_deployment.ipynb']],
 },
 'SEMMA':{
  'output':'SEMMA/notebooks/video_walkthrough.ipynb',
  'title':'SEMMA F1 Next-Lap Pit Prediction',
  'runtime':'About 12–16 minutes',
  'sections':[
   ('Sample','Show the validated files, target prevalence and 60/20/20 split. Explain why the final feature representation required a pre-model split correction.'),
   ('Explore','Walk through target balance, distributions, correlations and the warning that synthetic labels do not prove real event chronology.'),
   ('Modify','Explain the end-of-current-lap prediction assumption, seven-feature whitelist and fold-local preprocessing.'),
   ('Model','Compare the prior baseline, logistic regression and histogram gradient boosting; point to grouped CV and validation selection.'),
   ('Assess','Show the once-opened assessment metrics, bootstrap interval, calibration and compound slices; do not present the 0.5 flag as an action threshold.'),
   ('Scoring demonstration','Run through the local scorer and explain why this synthetic-data demo is not a real pit-wall recommendation.'),
  ],
  'sources':[f'SEMMA/notebooks/{n}' for n in ['01_sample.ipynb','02_explore.ipynb','03_modify.ipynb','04_model.ipynb','05_assess.ipynb','06_scoring_demo.ipynb']],
 },
 'KDD':{
  'output':'KDD/notebooks/video_walkthrough.ipynb',
  'title':'KDD NBA Player Archetype Discovery',
  'runtime':'About 10–14 minutes',
  'sections':[
   ('Selection','Define the player-season population, years and minutes/game thresholds; explain why repeated player seasons are not independent people.'),
   ('Preprocessing','Show trade aggregation, identity/duplicate handling and excluded records.'),
   ('Transformation','Explain the rate and shot-mix features and season normalization before clustering.'),
   ('Data Mining','Compare clustering choices and show the saved selection evidence.'),
   ('Interpretation and Evaluation','Interpret the three broad style groups, stability and modest separation; avoid treating clusters as fixed player identities.'),
  ],
  'sources':['KDD/notebooks/nba_player_archetypes_kdd.ipynb'],
 },
}

def source_text(cell):
    return ''.join(cell.source) if isinstance(cell.source,list) else cell.source

def presenter_cell(section,description,index,total):
    return nbformat.v4.new_markdown_cell(
      f"## Video section {index:02d}/{total:02d}: {section}\n\n"
      f"**Presenter cue:** {description}\n\n"
      "**Screen-share action:** Scroll through the phase explanation and saved code/output. Point viewers to the corresponding report/artifact when it is named."
    )

def build(name,spec):
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Cell is missing an id field')
        phase_nbs=[nbformat.read(ROOT/p,as_version=4) for p in spec['sources']]
    cells=[nbformat.v4.new_markdown_cell(
      f"# Video walkthrough — {spec['title']}\n\n"
      f"**Suggested runtime:** {spec['runtime']}.\n\n"
      "Use this as one continuous notebook while recording. It combines the detailed phase notebooks in methodology order and adds presenter cues. Saved outputs are carried over from the separate phase notebooks; code-cell execution counters are cleared because those source notebooks were run in separate sessions. **This combined notebook has not been executed as one end-to-end run.** Use the phase notebooks and project instructions for clean-runtime execution.\n\n"
      "## Recording flow\n\n"
      "1. Introduce the question, dataset and scope.\n"
      "2. Follow each section cue and show its evidence.\n"
      "3. Explain the main limitation before the final result.\n"
      "4. Finish with the local demonstration and remaining coursework checks.\n\n"
      "This is a walkthrough aid. It does not replace the detailed reports, independent Claude/GPT-5 critiques, student verification or Colab evidence."
    )]
    if len(phase_nbs)==len(spec['sections']):
        section_index=0
        for source_nb,section in zip(phase_nbs,spec['sections']):
            section_index+=1
            cells.append(presenter_cell(section[0],section[1],section_index,len(spec['sections'])))
            # Keep every original cell—including the phase title and saved
            # output—so the phase work remains directly inspectable.
            for original in source_nb.cells:
                c=deepcopy(original)
                if c.cell_type=='code': c.execution_count=None
                cells.append(c)
    else:
        # KDD already has one detailed notebook. Add a presenter cue immediately
        # before each numbered KDD stage heading without copying the notebook.
        source_nb=phase_nbs[0]
        cues={str(i):section for i,section in enumerate(spec['sections'],start=1)}
        inserted=set()
        for original in source_nb.cells:
            raw=source_text(original)
            match=re.search(r'^#\s+([1-5])\.\s+',raw,re.MULTILINE) if original.cell_type=='markdown' else None
            if match and match.group(1) in cues and match.group(1) not in inserted:
                idx=int(match.group(1)); section=cues[match.group(1)]
                cells.append(presenter_cell(section[0],section[1],idx,len(spec['sections'])))
                inserted.add(match.group(1))
            c=deepcopy(original)
            if c.cell_type=='code': c.execution_count=None
            cells.append(c)
        if len(inserted)!=len(spec['sections']):
            raise ValueError(f'Could not place every KDD presenter cue: found {sorted(inserted)}')
    cells.append(nbformat.v4.new_markdown_cell(
      "## Close the video\n\n"
      "Summarize what the methodology contributed, what the measured result does and does not establish, and where the final report and reproducibility evidence live. State clearly that local notebook execution is not the same as student verification or a clean Colab run."
    ))
    metadata=deepcopy(phase_nbs[0].metadata)
    metadata['video_walkthrough']={'source_notebooks':spec['sources'],'saved_outputs':'preserved from phase-level notebooks','combined_run':'not executed as one end-to-end notebook'}
    notebook=nbformat.v4.new_notebook(cells=cells,metadata=metadata)
    _,notebook=nbformat.validator.normalize(notebook)
    nbformat.validate(notebook)
    expected_code=[source_text(c) for nb in phase_nbs for c in nb.cells if c.cell_type=='code']
    actual_code=[source_text(c) for c in notebook.cells if c.cell_type=='code']
    expected_outputs=sum(len(c.outputs) for nb in phase_nbs for c in nb.cells if c.cell_type=='code')
    actual_outputs=sum(len(c.outputs) for c in notebook.cells if c.cell_type=='code')
    cue_count=sum(c.cell_type=='markdown' and '## Video section ' in source_text(c) for c in notebook.cells)
    if actual_code!=expected_code or actual_outputs!=expected_outputs or cue_count!=len(spec['sections']):
        raise RuntimeError(f'{name}: consolidation changed source code, saved outputs or presenter cue count.')
    destination=ROOT/spec['output'];destination.parent.mkdir(parents=True,exist_ok=True)
    nbformat.write(notebook,destination)
    return {'methodology':name,'output':spec['output'],'source_notebooks':len(spec['sources']),'cells':len(cells),'code_cells':len(actual_code),'code_outputs_preserved':actual_outputs,'presenter_cues':cue_count}

def main():
    results=[build(name,spec) for name,spec in PROJECTS.items()]
    out=ROOT/'artifacts'/'video_walkthrough_notebooks.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps({'status':'built_and_schema_validated_not_end_to_end_executed','projects':results},indent=2)+'\n',encoding='utf-8')
    print(json.dumps(results,indent=2))

if __name__=='__main__': main()
