# Sample verification evidence

Five behavioral tests passed on synthetic fixtures: group-disjoint and reproducible partitioning; grouping independent of IDs/labels; rejection of invalid source contracts; clear missing-file failure without invented outputs; and rejection of changed sources after freeze.

The Sample notebook executed four code cells in a fresh local Windows Jupyter kernel with zero errors. It explicitly recorded `official_sampling: not_executed`. Fixture tests ran separately and are not the selected F1 dataset. Saved outputs and `sample_verification.json` distinguish code checks from real analysis.

That initial no-data run is historical. The user subsequently supplied the actual competition files; Sample now executed on them and froze partitions, and Explore executed on training only. See `explore_notes.md`, `sample_verification.json` and `explore_verification.json` for current evidence. No model or predictive score exists yet. Clean Colab execution, student manual checks and genuine external critique/revision rounds remain pending.
