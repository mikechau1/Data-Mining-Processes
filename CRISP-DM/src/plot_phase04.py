"""Validation-only comparison and calibration plot; no final-test input."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.calibration import calibration_curve

ROOT = Path(__file__).resolve().parents[1]


def plot():
    artifacts = ROOT / 'artifacts/phase04'
    with (artifacts / 'validation_comparison.csv').open() as f:
        comparison = list(csv.DictReader(f))
    with (artifacts / 'validation_predictions.csv').open() as f:
        predictions = list(csv.DictReader(f))
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
    names = [r['candidate'] for r in comparison]
    axes[0].barh(names, [float(r['log_loss']) for r in comparison], color=['#87949e','#517f9f','#22577a'])
    axes[0].set(title='Validation probability error (lower is better)', xlabel='Mean log loss (natural-log units)', ylabel='Candidate model')
    axes[1].plot([0,1],[0,1], color='gray', linestyle='--', label='Perfect calibration')
    for name in names:
        rows = [r for r in predictions if r['candidate'] == name]
        observed, predicted = calibration_curve([int(r['target']) for r in rows],
                    [float(r['probability']) for r in rows], n_bins=10, strategy='uniform')
        axes[1].plot(predicted, observed, marker='o', label=name)
    axes[1].set(title='Validation reliability (10 fixed probability bins)', xlabel='Mean predicted home-win probability', ylabel='Observed home-win fraction', xlim=(0,1), ylim=(0,1))
    axes[1].legend(fontsize=8)
    fig.suptitle('NBA 2020–21 validation season | 1,051 retained games')
    fig.text(0.01,-0.04,'Source: selected Kaggle snapshot; training ends 2020-08-14. Final test excluded. Sparse bins have substantial uncertainty.',fontsize=9)
    destination = ROOT / 'figures/phase04_validation_comparison.png'
    destination.parent.mkdir(exist_ok=True)
    fig.savefig(destination, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print('Saved', destination)
    return destination


if __name__ == '__main__':
    plot()
