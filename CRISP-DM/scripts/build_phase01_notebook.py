"""Build the Phase 1 notebook from its versioned methodology report."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
report = (root / "reports" / "01_business_understanding.md").read_text(encoding="utf-8")


def markdown(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


cells = [markdown(
    "# CRISP-DM: NBA game winner prediction\n\n"
    "Phase 1 — Business Understanding. This notebook contains the project design, "
    "not experimental results. Run the environment check, read each section, then "
    "complete the external critique and manual verification records. "
    "Dataset acquisition and analysis begin in Phase 2.\n"
)]
for index, section in enumerate(report.split("\n## ")):
    cells.append(markdown(section if index == 0 else "## " + section))
cells.extend([
    markdown("## Executable environment check\n\nThis standard-library check runs locally or in Colab. "
             "It confirms a Python runtime only; it does not verify data, models, or Colab execution."),
    {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": [
        "import platform\n", "import sys\n",
        "print('Python:', sys.version.split()[0])\n",
        "print('Platform:', platform.system())\n",
        "print('Project: CRISP-DM NBA pregame home-win probabilities')\n",
        "print('Status: Phase 1 draft; no data loaded and no model trained')\n",
    ]},
    markdown("## Student verification record\n\n"
             "After opening this notebook in Google Colab, run all cells from a clean runtime. "
             "Record the date, runtime details, output evidence, and your name in your submitted copy. "
             "Review the proposed scope and acceptance criteria. Save genuine Claude/GPT-5 critique "
             "responses and the revised sections before marking Phase 1 reviewed.\n\n"
             "Current status: student review, external critiques, and clean Colab run pending.")
])
notebook = {
    "cells": cells,
    "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                 "language_info": {"name": "python"}, "colab": {"provenance": []}},
    "nbformat": 4, "nbformat_minor": 4,
}
destination = root / "notebooks" / "01_business_understanding.ipynb"
destination.parent.mkdir(parents=True, exist_ok=True)
destination.write_text(json.dumps(notebook, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Built {destination.name}: {len(cells)} cells")
