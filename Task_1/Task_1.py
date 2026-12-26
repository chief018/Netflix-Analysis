AUTHOR = "Mohamed Saajidh M."

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis_utils import load_data, save_table


def main():
    parser = argparse.ArgumentParser(description="Analyze Netflix catalogue content mix.")
    parser.add_argument("dataset", nargs="?")
    args = parser.parse_args()
    data = load_data(args.dataset)
    summary = data.groupby("type").size().rename("titles").reset_index()
    summary["percent"] = (summary["titles"] / len(data) * 100).round(1)
    save_table(summary, "Task_1/task_1_content_mix.csv")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
