"""Recreate the KDD analysis from downloaded source files."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import selection
import preparation
import mining


if __name__ == '__main__':
    selection.run()
    preparation.run()
    mining.run()
