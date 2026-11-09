"""Reproducible exploratory clustering; positions never enter model fitting."""
import hashlib
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.mixture import GaussianMixture
from threadpoolctl import threadpool_limits

from preparation import FEATURES, raw_features, select_seasons, transform

ROOT = Path(__file__).resolve().parents[1]
SEED = 42


def evaluate(labels, matrix, sample):
    counts = np.bincount(labels)
    return dict(silhouette=float(silhouette_score(matrix[sample], labels[sample])),
                davies_bouldin=float(davies_bouldin_score(matrix, labels)),
                calinski_harabasz=float(calinski_harabasz_score(matrix, labels)),
                smallest_cluster=int(counts.min()), smallest_cluster_fraction=float(counts.min() / len(labels)))


def choose_k(scores):
    candidates = scores.loc[(scores['algorithm'] == 'KMeans') & scores['smallest_cluster_fraction'].ge(0.02)]
    if candidates.empty:
        raise ValueError('No candidate satisfies the prespecified 2% minimum cluster size.')
    best = candidates['silhouette'].max()
    # A small advantage in an internal diagnostic does not justify extra groups.
    return int(candidates.loc[candidates['silhouette'].ge(best - 0.01), 'k'].min())


def run():
    out = ROOT / 'artifacts/mining'
    out.mkdir(parents=True, exist_ok=True)
    (ROOT / 'models').mkdir(exist_ok=True)
    (ROOT / 'figures').mkdir(exist_ok=True)
    cohort = pd.read_csv(ROOT / 'data/processed/player_seasons.csv')
    values = pd.read_csv(ROOT / 'data/processed/normalized_features.csv')[FEATURES].to_numpy()
    sample = np.random.default_rng(SEED).choice(len(values), min(2000, len(values)), replace=False)
    protocol = dict(seed=SEED, k_candidates=list(range(3, 9)), silhouette_sample_size=len(sample),
                    kmeans_n_init=20, gmm_n_init=3, gmm_covariance='diag',
                    selection='KMeans only: minimum group fraction 2%; smallest k within 0.01 of maximum silhouette.',
                    alternative='Diagonal Gaussian mixture is a sensitivity comparison; BIC is comparable only among GMM fits.',
                    stability='10 refits on 80% of display-name groups; ARI on omitted-name player-seasons.',
                    limitation='Exploratory full-cohort discovery, without an untouched predictive test set.')
    (out / 'search_protocol.json').write_text(json.dumps(protocol, indent=2) + '\n', encoding='utf-8')
    models, rows = {}, []
    with threadpool_limits(limits=1):
        for k in protocol['k_candidates']:
            km = KMeans(n_clusters=k, n_init=20, random_state=SEED).fit(values)
            models[k] = km
            rows.append(dict(algorithm='KMeans', k=k, inertia=float(km.inertia_), bic=None,
                             **evaluate(km.labels_, values, sample)))
            gm = GaussianMixture(n_components=k, covariance_type='diag', n_init=3, random_state=SEED).fit(values)
            if not gm.converged_:
                raise RuntimeError(f'GMM candidate k={k} did not converge.')
            rows.append(dict(algorithm='GaussianMixture_diag', k=k, inertia=None, bic=float(gm.bic(values)),
                             **evaluate(gm.predict(values), values, sample)))
        leaderboard = pd.DataFrame(rows)
        leaderboard.to_csv(out / 'candidate_scores.csv', index=False)
        k = choose_k(leaderboard)
        model = models[k]
        labels = model.labels_
        # Grouping by display name conservatively keeps same-name seasons together.
        names = np.array(sorted(cohort['Player'].unique()))
        rng = np.random.default_rng(SEED)
        stability = []
        for replicate in range(10):
            retained_names = rng.choice(names, int(len(names) * 0.8), replace=False)
            mask = cohort['Player'].isin(retained_names).to_numpy()
            # Refit clipping and season statistics too, to measure the full pipeline.
            _, _, fit_contract = transform(cohort.loc[mask].reset_index(drop=True))
            reference = apply_contract(cohort, fit_contract)
            refit = KMeans(n_clusters=k, n_init=20, random_state=SEED + replicate + 1).fit(reference[mask])
            stability.append(dict(replicate=replicate, heldout_player_seasons=int((~mask).sum()),
                                  adjusted_rand=float(adjusted_rand_score(labels[~mask], refit.predict(reference[~mask])))))
        pd.DataFrame(stability).to_csv(out / 'grouped_refit_stability.csv', index=False)
        source = pd.read_csv(ROOT / 'data/raw/Seasons_Stats.csv')
        sensitivity = []
        reference_index = pd.MultiIndex.from_frame(cohort[['Year', 'Player']])
        for minutes in [250, 1000]:
            altered, _, _ = select_seasons(source, minimum_minutes=minutes)
            _, altered_z, _ = transform(altered)
            refit = KMeans(n_clusters=k, n_init=20, random_state=SEED).fit(altered_z)
            altered_index = pd.MultiIndex.from_frame(altered[['Year', 'Player']])
            common = reference_index.intersection(altered_index)
            first = reference_index.get_indexer(common)
            second = altered_index.get_indexer(common)
            sensitivity.append(dict(minimum_minutes=minutes, player_seasons=len(altered), common_player_seasons=len(common),
                                    adjusted_rand=float(adjusted_rand_score(labels[first], refit.labels_[second]))))
        pd.DataFrame(sensitivity).to_csv(out / 'participation_sensitivity.csv', index=False)
    distances = model.transform(values)
    nearest = np.sort(distances, axis=1)[:, :2]
    margins = (nearest[:, 1] - nearest[:, 0]) / np.maximum(nearest[:, 1], 1e-12)
    assignments = cohort[['Year', 'Player', 'Pos', 'Age', 'Tm', 'G', 'MP']].assign(cluster=labels,
                    centroid_distance=distances[np.arange(len(values)), labels], relative_distance_margin=margins)
    assignments.to_csv(out / 'assignments.csv', index=False)
    profiles = pd.DataFrame(model.cluster_centers_, columns=FEATURES).rename_axis('cluster')
    profiles.to_csv(out / 'centroid_profiles_z.csv')
    raw_features(cohort).assign(cluster=labels).groupby('cluster').median().to_csv(out / 'median_profiles_raw.csv')
    pd.crosstab(assignments['cluster'], assignments['Pos'], normalize='index').to_csv(out / 'position_composition.csv')
    pd.crosstab(assignments['Year'], assignments['cluster'], normalize='index').to_csv(out / 'season_composition.csv')
    representatives = assignments.sort_values('centroid_distance').groupby('cluster', sort=True).head(5).sort_values(['cluster', 'centroid_distance'])
    representatives.to_csv(out / 'representative_seasons.csv', index=False)
    bundle = dict(model=model, feature_contract=json.loads((ROOT / 'artifacts/preparation/feature_contract.json').read_text()),
                  features=FEATURES, source_sha256=hashlib.sha256((ROOT / 'data/raw/Seasons_Stats.csv').read_bytes()).hexdigest(),
                  cohort_sha256=hashlib.sha256((ROOT / 'data/processed/player_seasons.csv').read_bytes()).hexdigest())
    joblib.dump(bundle, ROOT / 'models/archetypes.joblib')
    projection = PCA(n_components=2).fit(values)
    points = projection.transform(values)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    image = axes[0].imshow(profiles.to_numpy(), aspect='auto', cmap='RdBu_r', vmin=-2, vmax=2)
    axes[0].set_xticks(range(len(FEATURES)), [x.replace('_per36', '/36').replace('three_point_attempt_share', '3PA/FGA') for x in FEATURES], rotation=65, ha='right')
    axes[0].set_yticks(range(k), [f'Group {i}' for i in range(k)])
    axes[0].set_title('Cluster centroids: season-relative style')
    axes[0].set_xlabel('Statistical style feature')
    axes[0].set_ylabel('K-means group')
    fig.colorbar(image, ax=axes[0], label='Within-season z score')
    for group in range(k):
        mask = labels == group
        axes[1].scatter(points[mask, 0], points[mask, 1], s=3, alpha=0.25, label=f'Group {group}')
    axes[1].legend(markerscale=3, fontsize=8)
    axes[1].set_xlabel(f'PC1 ({projection.explained_variance_ratio_[0]:.1%} variance)')
    axes[1].set_ylabel(f'PC2 ({projection.explained_variance_ratio_[1]:.1%} variance)')
    axes[1].set_title('PCA view; clustering uses all nine features')
    fig.text(0.5, 0.01, 'Source: drgilermo/nba-players-stats; retained 1980–2017 player-seasons. Colors identify K-means groups.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(ROOT / 'figures/archetype_profiles.png', dpi=160)
    plt.close(fig)
    chosen = leaderboard.loc[(leaderboard['algorithm'] == 'KMeans') & leaderboard['k'].eq(k)].iloc[0]
    summary = dict(player_seasons=len(cohort), distinct_display_names=int(cohort['Player'].nunique()),
                    selected_k=k, silhouette=float(chosen['silhouette']),
                    group_sizes=assignments['cluster'].value_counts().sort_index().to_dict(),
                    median_grouped_refit_ari=float(np.median([s['adjusted_rand'] for s in stability])),
                    minimum_grouped_refit_ari=float(min(s['adjusted_rand'] for s in stability)),
                    near_boundary_fraction=float((margins < 0.1).mean()),
                    boundary_definition='relative distance margin below 0.10; descriptive diagnostic, not a probability',
                    participation_sensitivity=sensitivity,
                    pca_two_component_variance=float(projection.explained_variance_ratio_.sum()),
                    model_sha256=hashlib.sha256((ROOT / 'models/archetypes.joblib').read_bytes()).hexdigest(),
                    claims='Exploratory statistical groups, not validated ground-truth basketball roles.',
                    external_review='pending', student_verification='pending', clean_colab='pending')
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))
    return summary


def apply_contract(cohort, contract):
    features = raw_features(cohort)
    clipped = features.clip(lower=pd.Series(contract['lower_clip']), upper=pd.Series(contract['upper_clip']), axis='columns')
    means = pd.DataFrame.from_dict(contract['within_season_mean'], orient='index')
    scales = pd.DataFrame.from_dict(contract['within_season_scale'], orient='index')
    means.index = means.index.astype(int)
    scales.index = scales.index.astype(int)
    return ((clipped - means.loc[cohort['Year']].set_axis(cohort.index)) / scales.loc[cohort['Year']].set_axis(cohort.index))[FEATURES].to_numpy()


if __name__ == '__main__':
    run()
