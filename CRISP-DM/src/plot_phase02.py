"""Training-only Phase 2 plots from audited summary artifacts."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def plot():
    artifacts = ROOT / 'artifacts' / 'phase02'
    figures = ROOT / 'figures'
    figures.mkdir(exist_ok=True)
    summary = json.loads((artifacts / 'summary.json').read_text())
    training = summary['training_target']
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), constrained_layout=True)
    axes[0].bar(['Home win', 'Away win'], [training['home_wins'], training['rows'] - training['home_wins']], color=['#22577a', '#87949e'])
    axes[0].set(title='Training outcome counts', xlabel='Game outcome', ylabel='Games (count)')
    with (artifacts / 'training_target_by_season.csv').open() as f:
        seasons = list(csv.DictReader(f))
    axes[1].plot([int(r['season']) for r in seasons], [100 * float(r['home_win_rate']) for r in seasons], marker='o', color='#22577a')
    axes[1].axhline(50, color='gray', linestyle='--', label='50% reference')
    axes[1].set(title='Training home-win rate by season', xlabel='Season starting year', ylabel='Home wins (% of games)')
    axes[1].legend()
    fig.suptitle('NBA regular-season training data only | 2003–2019 season labels')
    fig.text(0.01, -0.04, 'Source: Nathan Lauga / Kaggle snapshot downloaded 2026-11-09. Validation and final test excluded.', fontsize=9)
    path = figures / 'phase02_training_outcomes.png'
    fig.savefig(path, dpi=160, bbox_inches='tight')
    plt.close(fig)
    print('Saved', path)
    return path


if __name__ == '__main__':
    plot()
