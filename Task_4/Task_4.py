AUTHOR = "Mohamed Saajidh M."

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis_utils import load_data, save_table


def main():
    parser = argparse.ArgumentParser(description="Compare original release and catalogue addition trends.")
    parser.add_argument("dataset", nargs="?")
    args = parser.parse_args()
    data = load_data(args.dataset)
    release = data.dropna(subset=["release_year"]).groupby(["release_year", "type"]).size().rename("titles").reset_index()
    added = data.dropna(subset=["date_added"]).assign(added_year=lambda x: x["date_added"].dt.year).groupby(["added_year", "type"]).size().rename("titles").reset_index()
    save_table(release, "Task_4/task_4_release_year_trend.csv")
    save_table(added, "Task_4/task_4_date_added_trend.csv")
    print("Release year and date added are saved separately.")


if __name__ == "__main__":
    main()
