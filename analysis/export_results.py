"""Wyniki obliczeń w formacie CSV oraz JSON. Standardowa biblioteka Pythona."""
import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path
from model import ROOT, by_year, matched_november, project_costs, task_counts, scenarios, statistics


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "wyniki")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, func in (
        ("finanse.csv", by_year),
        ("porownanie_I_XI.csv", matched_november),
        ("koszty_projektow.csv", project_costs),
        ("statusy_zadan_2025.csv", task_counts),
        ("scenariusze.csv", scenarios),
    ):
        write_csv(args.out / name, func())
    (args.out / "statystyki.json").write_text(
        json.dumps(statistics(), indent=2, ensure_ascii=False, default=str) + "\n",
        encoding="utf-8",
    )
    print(f"Wyniki: {args.out}")


if __name__ == "__main__":
    main()
