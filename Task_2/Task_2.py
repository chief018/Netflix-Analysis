AUTHOR = "Mohamed Saajidh M."

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis_utils import load_data, split_values, save_table


def main():
    parser = argparse.ArgumentParser(description="Analyze title availability by country.")
    parser.add_argument("dataset", nargs="?")
    args = parser.parse_args()
    data = load_data(args.dataset)
    values = split_values(data["country"])
    values = values[values.ne("") & values.str.casefold().ne("not given")]
    summary = values.value_counts().rename_axis("country").reset_index(name="title_associations")
    summary["percent_of_associations"] = (summary["title_associations"] / summary["title_associations"].sum() * 100).round(1)
    save_table(summary, "Task_2/task_2_country_representation.csv")
    print(summary.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
