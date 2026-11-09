# 4. Data mining

## Search protocol

Compare K-means with `k=3,...,8`, 20 initializations and random seed 42. Compare diagonal-covariance Gaussian mixtures over the same component counts with three initializations. Use the same deterministic 2,000-row sample for silhouette comparisons; compute Davies–Bouldin and Calinski–Harabasz scores on the whole eligible cohort. Check mixture convergence.

Select among K-means candidates with no cluster below 2% of the population. Choose the smallest k within 0.01 of the highest sampled silhouette. Save the protocol before candidate fitting, then retain all candidate metrics. Gaussian mixtures offer an alternative shape assumption; their BIC values can be compared with one another, not with K-means inertia. The compact K-means solution is the primary interpretable demonstration model, not an algorithm chosen through an untouched benchmark.

## Results

Within this tested range, **k=3** wins with silhouette **0.20887**, Davies–Bouldin **1.57682**, and Calinski–Harabasz **3773.40**. Group sizes are 4,506, 3,625 and 3,198. K-means silhouette declines as k rises to eight. Gaussian-mixture silhouettes are lower; mixture BIC decreases across the tested range, reaching its lowest tested value at eight components. This disagreement reflects differing objectives and does not establish that three is a uniquely true number of basketball roles.

The primary solution sits at the lower search boundary. Counts below three were excluded by the initial goal of a multi-archetype summary; the project does not claim to have ruled out two broader groups or a continuous representation. The 2% size and 0.01 simplicity criteria are design choices, not universal statistical standards.

## Reproducible outputs

Save the candidate leaderboard, search protocol, fitted model, source/model fingerprints, assignments, centroid distances, raw median profiles, normalized centroids, position/season composition and representative seasons. Cluster numbers are arbitrary identifiers. Only local artifacts produced by this project should be loaded through joblib.

![Centroids and PCA view](../figures/archetype_profiles.png)
