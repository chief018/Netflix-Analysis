AUTHOR = "Mohamed Saajidh M."

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis_utils import load_data, split_values, save_table


def main():
    parser = argparse.ArgumentParser(description="Analyze category representation by content type.")
    parser.add_argument("dataset", nargs="?")
    args = parser.parse_args()
    data = load_data(args.dataset)
    detail = data[["show_id", "type", "listed_in"]].copy()
    detail["listed_in"] = detail["listed_in"].str.split(", ")
    detail = detail.explode("listed_in").rename(columns={"listed_in": "category"})
    detail = detail[detail["category"].notna() & detail["category"].ne("")]
    summary = detail.groupby(["category", "type"]).size().rename("title_associations").reset_index()
    save_table(summary, "Task_5/task_5_category_by_type.csv")
    print(summary.sort_values("title_associations", ascending=False).head(10).to_string(index=False))


if __name__ == "__main__":
    main()
