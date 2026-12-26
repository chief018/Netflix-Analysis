AUTHOR = "Mohamed Saajidh M."

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "Dataset"
OUTPUT_DIR = ROOT
REQUIRED = {"show_id", "type", "title", "country", "date_added", "release_year", "rating", "listed_in"}


def load_data(path=None):
    if path is None:
        candidates = sorted(DATA_DIR.glob("*.csv"))
        if not candidates:
            raise FileNotFoundError("Place a CSV file in the Dataset folder or pass its path.")
        path = candidates[0]
    frame = pd.read_csv(path, dtype={"show_id": "string"})
    frame.columns = frame.columns.str.strip().str.lower()
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError("Dataset is missing required columns: " + ", ".join(sorted(missing)))
    frame["release_year"] = pd.to_numeric(frame["release_year"], errors="coerce").astype("Int64")
    frame["date_added"] = pd.to_datetime(frame["date_added"], errors="coerce")
    for column in ["type", "country", "rating", "listed_in"]:
        frame[column] = frame[column].fillna("").astype(str).str.strip()
    return frame


def split_values(series):
    return series.fillna("").astype(str).str.split(", ").explode().str.strip()


def save_table(frame, name):
    target = OUTPUT_DIR / name
    frame.to_csv(target, index=False)
    return target
