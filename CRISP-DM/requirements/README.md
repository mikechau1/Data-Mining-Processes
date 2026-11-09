# Verified environments

`phase02-lock.txt`, `phase04-lock.txt`, and `phase06-lock.txt` preserve installed package versions from local Windows Python 3.14 verification. They document the runtime rather than guaranteeing compatibility with every Python version or platform.

For the scoring interface, `../deployment/requirements.txt` lists direct runtime dependencies. Model loading requires the frozen scikit-learn version. The evaluation/deployment Colab notebooks check those dependencies explicitly. Do not regenerate the frozen model to accommodate a different environment after inspecting the final test.
