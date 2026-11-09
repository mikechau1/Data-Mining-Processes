"""Final evaluation figure from cached results, without model fitting."""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def plot():
    out=ROOT/'artifacts/phase05'
    summary=json.loads((out/'summary.json').read_text())
    with (out/'calibration_bins.csv').open() as f:
        bins=[r for r in csv.DictReader(f) if int(r['games'])]
    with (out/'slice_metrics.csv').open() as f:
        months=[r for r in csv.DictReader(f) if r['slice_type']=='month']
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    axes[0,0].bar(['Pre-test frequency','Frozen boosting'],[summary['baseline']['log_loss'],summary['model']['log_loss']],color=['#87949e','#22577a'])
    axes[0,0].set(title='Final-test log loss (lower is better)',xlabel='Predictor',ylabel='Mean log loss (natural-log units)')
    axes[0,1].plot([0,1],[0,1],color='gray',linestyle='--',label='Perfect calibration')
    x=[float(r['mean_probability']) for r in bins]
    y=[float(r['observed_home_win_rate']) for r in bins]
    axes[0,1].plot(x,y,color='#22577a',label='Frozen model')
    axes[0,1].scatter(x,y,s=[max(10,int(r['games'])) for r in bins],color='#22577a',alpha=0.7)
    axes[0,1].set(title='Reliability; marker area reflects bin count',xlabel='Predicted home-win probability',ylabel='Observed home-win fraction',xlim=(0,1),ylim=(0,1))
    axes[0,1].legend()
    cm=np.array(summary['confusion_matrix'])
    axes[1,0].imshow(cm,cmap='Blues')
    for (i,j),v in np.ndenumerate(cm):
        axes[1,0].text(j,i,str(v),ha='center',va='center',color='white' if v>cm.max()/2 else 'black')
    axes[1,0].set(title='Confusion matrix (games); threshold 0.50',xlabel='Predicted winner',ylabel='Actual winner',xticks=[0,1],yticks=[0,1],xticklabels=['Away','Home'],yticklabels=['Away','Home'])
    axes[1,1].axhline(0,color='gray',linestyle='--')
    axes[1,1].bar([r['slice_id'] for r in months],[float(r['mean_loss_reduction']) for r in months],color='#22577a')
    axes[1,1].set(title='Monthly loss reduction; descriptive slices',xlabel='Calendar month',ylabel='Baseline minus model log loss')
    axes[1,1].tick_params(axis='x',rotation=40)
    fig.suptitle('NBA 2021–22 final test | 1,230 regular-season games | frozen model')
    fig.text(0.01,-0.025,'Source: selected Kaggle snapshot; held-out dates 2021-10-19 to 2022-04-10. No test-driven tuning. Reliability bins have sampling uncertainty.',fontsize=8)
    path=ROOT/'figures/phase05_final_evaluation.png'
    fig.savefig(path,dpi=150,bbox_inches='tight');plt.close(fig)
    print('Saved',path)
    return path


if __name__ == '__main__':
    plot()
