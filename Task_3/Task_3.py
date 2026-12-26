AUTHOR = "Mohamed Saajidh M."

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis_utils import load_data, save_table


def main():
    parser = argparse.ArgumentParser(description="Analyze rating labels by content type.")
    parser.add_argument("dataset", nargs="?")
    args = parser.parse_args()
    data = load_data(args.dataset)
    data["rating_label"] = data["rating"].replace("", "Missing")
    summary = data.groupby(["rating_label", "type"]).size().rename("titles").reset_index()
    save_table(summary, "Task_3/task_3_rating_by_type.csv")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
