"""Training-only SEMMA exploration; no validation/assessment labels are loaded."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
TARGET='PitNextLap'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def range_checks(frame):
    tests={
        'nonpositive_lap_number':frame['LapNumber']<1,
        'negative_tyre_life':frame['TyreLife']<0,
        'position_outside_1_to_22':~frame['Position'].between(1,22),
        'nonpositive_lap_time':frame['LapTime (s)']<=0,
        'race_progress_outside_0_to_1':~frame['RaceProgress'].between(0,1),
        'stint_less_than_one':frame['Stint']<1,
        'nonbinary_pitstop':~frame['PitStop'].isin([0,1]),
    }
    return {key:int(mask.sum()) for key,mask in tests.items()}


def run(root=ROOT):
    root=Path(root)
    contract_path=root/'artifacts/sample/sampling_contract.json'
    if not contract_path.exists():
        raise FileNotFoundError('Run Sample on the official files before Explore.')
    contract=json.loads(contract_path.read_text())
    path=root/'data/processed/train.csv'
    if sha(path)!=contract['output_sha256']['data/processed/train.csv']:
        raise ValueError('Frozen training data changed.')
    frame=pd.read_csv(path,dtype={'id':str})
    required={'Driver','Compound','Race','Year','PitStop','LapNumber','Stint','TyreLife','Position','LapTime (s)','LapTime_Delta','Cumulative_Degradation','RaceProgress','Position_Change',TARGET,'id'}
    if set(frame)!=required:
        raise ValueError('Unexpected actual schema: update exploration explicitly before continuing.')
    if frame[TARGET].isna().any() or not frame[TARGET].isin([0,1]).all():
        raise ValueError('Invalid training target.')
    out=root/'artifacts/explore'
    figures=root/'figures'
    out.mkdir(parents=True,exist_ok=True);figures.mkdir(exist_ok=True)
    features=[c for c in frame if c not in ('id',TARGET)]
    numeric=frame[features].select_dtypes(include='number')
    description=numeric.describe(percentiles=[0.01,0.25,0.5,0.75,0.99]).T
    description.to_csv(out/'numeric_summary.csv',index_label='feature')
    profile=pd.DataFrame([dict(column=c,dtype=str(frame[c].dtype),missing=int(frame[c].isna().sum()),distinct=int(frame[c].nunique())) for c in frame])
    profile.to_csv(out/'training_profile.csv',index=False)
    categorical=[]
    for column in ('Driver','Compound','Race','Year','PitStop'):
        table=frame.groupby(column,dropna=False)[TARGET].agg(games='size',pit_rows='sum',pit_rate='mean').reset_index()
        table.insert(0,'feature',column)
        table=table.rename(columns={column:'value'})
        categorical.append(table)
    pd.concat(categorical,ignore_index=True).to_csv(out/'categorical_target_rates.csv',index=False)
    corr=frame[list(numeric.columns)+[TARGET]].corr(numeric_only=True)
    rank=frame[list(numeric.columns)+[TARGET]].corr(method='spearman',numeric_only=True)
    target_corr=pd.DataFrame({'pearson':corr[TARGET].drop(TARGET),'spearman':rank[TARGET].drop(TARGET)})
    target_corr.to_csv(out/'training_target_correlations.csv',index_label='feature')
    numeric_finite=bool(np.isfinite(numeric.to_numpy()).all())
    event=frame.groupby(['Year','Race']).agg(rows=('id','size'),unique_drivers=('Driver','nunique'))
    event.to_csv(out/'race_year_context.csv')
    grain=['Year','Race','Driver','LapNumber']
    grain_counts=frame.groupby(grain,dropna=False).size()
    ranges=range_checks(frame)
    diagnostics=dict(training_rows=len(frame),training_pit_rows=int(frame[TARGET].sum()),
                     training_pit_rate=float(frame[TARGET].mean()),training_nonpit_rate=float(1-frame[TARGET].mean()),
                     predictor_count=len(features),missing_values=int(frame.isna().sum().sum()),
                     all_numeric_predictors_finite=numeric_finite,
                     categorical_cardinality={c:int(frame[c].nunique()) for c in ('Driver','Compound','Race','Year')},
                     years=sorted(frame['Year'].unique().tolist()),range_flags=ranges,
                     maximum_distinct_drivers_in_race_year=int(event['unique_drivers'].max()),
                     repeated_driver_race_year_lap_groups=int((grain_counts>1).sum()),
                     rows_in_repeated_grain_groups=int(grain_counts[grain_counts>1].sum()),
                     strongest_absolute_numeric_correlations=target_corr['pearson'].abs().sort_values(ascending=False).head(5).to_dict(),
                     availability='PitStop and ambiguous derived-field timing need explicit review; association is not proof of availability.',
                     scope='Only frozen training rows opened. Validation, labeled assessment and competition scoring files are not loaded by this script.',
                     training_sha256=sha(path),sampling_contract_sha256=sha(contract_path))
    (out/'summary.json').write_text(json.dumps(diagnostics,indent=2)+'\n',encoding='utf-8')
    plot_overview(frame,figures/'02_training_exploration.png')
    fig,ax=plt.subplots(figsize=(10,9),layout='constrained')
    image=ax.imshow(corr.to_numpy(),vmin=-1,vmax=1,cmap='RdBu_r')
    labels=list(corr.columns)
    ax.set_xticks(range(len(labels)),labels=labels,rotation=70,ha='right',fontsize=8)
    ax.set_yticks(range(len(labels)),labels=labels,fontsize=8)
    ax.set(title='Training numeric correlations; same-row associations',xlabel='Numeric field',ylabel='Numeric field')
    fig.colorbar(image,ax=ax,label='Pearson correlation (unitless)')
    fig.text(0.01,-0.025,'Source: uploaded Kaggle S6E5 files, frozen training split only. Correlations do not establish pre-prediction availability.',fontsize=8)
    fig.savefig(figures/'02_training_correlations.png',dpi=150,bbox_inches='tight');plt.close(fig)
    print(json.dumps(diagnostics,indent=2))
    return diagnostics


def plot_overview(frame,destination):
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    counts=frame[TARGET].value_counts().reindex([0,1],fill_value=0)
    axes[0,0].bar(['No next-lap pit','Next-lap pit'],counts,color=['#87949e','#22577a'])
    axes[0,0].set(title='Training target distribution',xlabel='Recorded outcome',ylabel='Synthetic rows (count)')
    for value,label,color in [(0,'No next-lap pit','#87949e'),(1,'Next-lap pit','#22577a')]:
        axes[0,1].hist(frame.loc[frame[TARGET]==value,'TyreLife'],bins=np.linspace(0,max(1,frame['TyreLife'].max()),31),density=True,
                       histtype='step',linewidth=1.6,label=label,color=color)
    axes[0,1].set(title='Tyre-life distribution by training outcome',xlabel='TyreLife (recorded laps)',ylabel='Density (per lap)')
    axes[0,1].legend()
    compounds=frame['Compound'].value_counts().head(8).index
    summary=frame.groupby('Compound')[TARGET].agg(['size','mean']).reindex(compounds)
    axes[1,0].bar(summary.index.astype(str),summary['mean'],color='#22577a')
    axes[1,0].set(title='Training pit rate by compound (largest categories)',xlabel='Recorded compound',ylabel='Next-lap pit fraction')
    axes[1,0].tick_params(axis='x',rotation=25)
    bins=pd.cut(frame['RaceProgress'],bins=np.linspace(0,1,11),include_lowest=True)
    progress=frame.groupby(bins,observed=False)[TARGET].agg(['size','mean'])
    valid=progress['size']>0
    centers=np.arange(0.05,1,0.1)
    axes[1,1].plot(centers[valid],progress.loc[valid,'mean'],marker='o',color='#22577a')
    axes[1,1].set(title='Training pit rate by race-progress interval',xlabel='RaceProgress (0 to 1)',ylabel='Next-lap pit fraction')
    fig.suptitle(f'F1 pit prediction: Explore | {len(frame):,} frozen training rows')
    fig.text(0.01,-0.025,'Source: uploaded Kaggle Playground S6E5 files. Validation and labeled assessment excluded. Descriptive associations, not causal effects.',fontsize=8)
    fig.savefig(destination,dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    run()
