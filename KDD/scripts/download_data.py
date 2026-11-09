"""Download the selected Kaggle archive and extract only the three expected CSVs."""
from pathlib import Path
import sys
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from selection import DOWNLOAD_URL


def run():
    folder = ROOT / 'data/raw'
    folder.mkdir(parents=True, exist_ok=True)
    archive = folder / 'nba-players-stats.zip'
    if not archive.exists():
        with urlopen(DOWNLOAD_URL, timeout=90) as response:
            payload = response.read()
        staging = archive.with_suffix('.download')
        staging.write_bytes(payload)
        # Validate before promoting a failed HTML/auth response to a data file.
        with ZipFile(staging) as zipped:
            assert {'Players.csv', 'Seasons_Stats.csv', 'player_data.csv'}.issubset(zipped.namelist())
        staging.replace(archive)
    with ZipFile(archive) as zipped:
        for name in ['Players.csv', 'Seasons_Stats.csv', 'player_data.csv']:
            target = folder / name
            if not target.exists():
                target.write_bytes(zipped.read(name))
    print('Source files available locally. Inspect the selection manifest to verify the snapshot.')


if __name__ == '__main__':
    run()
