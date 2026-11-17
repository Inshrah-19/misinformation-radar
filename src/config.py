from pathlib import Path

# Project root = the folder that contains src/, data/, notebooks/ ...
ROOT = Path(__file__).resolve().parents[1]

DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
MODELS_DIR = ROOT / "models"
FIGURES_DIR = ROOT / "reports" / "figures"

RANDOM_STATE = 42          # use this seed everywhere

# Label coding for ALL datasets: 1 = Fake (positive class), 0 = Real
LABEL_FAKE = 1
LABEL_REAL = 0
LABEL_NAMES = {LABEL_REAL: "Real", LABEL_FAKE: "Fake"}

# Every cleaned dataset must have (at least) these columns
SCHEMA_COLUMNS = ["id", "title", "text", "label", "source_dataset", "subject", "date"]


def ensure_dirs():
    """Create the local folders that Git does not track."""
    for d in (DATA_RAW / "isot", DATA_RAW / "welfake", DATA_RAW / "pakistani",
              DATA_RAW / "live", DATA_INTERIM, DATA_PROCESSED, MODELS_DIR, FIGURES_DIR):
        d.mkdir(parents=True, exist_ok=True)