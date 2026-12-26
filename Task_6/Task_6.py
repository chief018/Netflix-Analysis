AUTHOR = "Mohamed Saajidh M."

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from generate_report import build_report


def main():
    parser = argparse.ArgumentParser(description="Create the consolidated executive analytics report.")
    parser.add_argument("dataset", nargs="?")
    args = parser.parse_args()
    print(build_report(args.dataset))


if __name__ == "__main__":
    main()
