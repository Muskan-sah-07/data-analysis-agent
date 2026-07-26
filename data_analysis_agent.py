#!/usr/bin/env python3
"""Simple data analysis agent script.

This script reads a CSV file, prints a summary of each column,
and shows the first few rows. It uses pandas if available,
otherwise it falls back to the standard csv module.
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable, List, Dict, Optional

try:
    import pandas as pd
except ImportError:  # pragma: no cover
    pd = None


def describe_rows(rows: Iterable[Dict[str, str]], max_rows: int = 5) -> List[Dict[str, str]]:
    return [row for _, row in zip(range(max_rows), rows)]


def infer_column_type(values: List[str]) -> str:
    if not values:
        return "unknown"

    def is_int(value: str) -> bool:
        try:
            int(value)
            return True
        except ValueError:
            return False

    def is_float(value: str) -> bool:
        try:
            float(value)
            return True
        except ValueError:
            return False

    cleaned = [value for value in values if value != ""]
    if not cleaned:
        return "empty"
    if all(is_int(value) for value in cleaned):
        return "integer"
    if all(is_float(value) for value in cleaned):
        return "float"
    return "string"


def summarize_csv(path: Path) -> None:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)

    if not rows:
        print("No data rows found.")
        return

    columns = rows[0].keys()
    print(f"Loaded {len(rows)} rows and {len(columns)} columns from {path.name}\n")

    for column in columns:
        values = [row[column] for row in rows]
        non_empty = [value for value in values if value != ""]
        distinct = len(set(non_empty))
        sample = Counter(non_empty).most_common(3)
        data_type = infer_column_type(non_empty)
        print(f"Column: {column}")
        print(f"  Type: {data_type}")
        print(f"  Non-empty: {len(non_empty)}")
        print(f"  Distinct values: {distinct}")
        print(f"  Top values: {sample}")
        print()

    print("First 5 rows:")
    for row in describe_rows(iter(rows), max_rows=5):
        print(row)


def summarize_with_pandas(path: Path) -> None:
    data = pd.read_csv(path)
    print(f"Loaded {len(data)} rows and {len(data.columns)} columns from {path.name}\n")
    print("Summary statistics:")
    print(data.describe(include="all", datetime_is_numeric=True).transpose())
    print("\nFirst 5 rows:")
    print(data.head(5).to_string(index=False))


def main() -> int:
    parser = argparse.ArgumentParser(description="Data Analysis Agent CLI")
    parser.add_argument(
        "csv_file",
        type=Path,
        help="Path to a CSV file to analyze",
    )
    parser.add_argument(
        "--use-pandas",
        action="store_true",
        help="Use pandas for analysis when available",
    )

    args = parser.parse_args()
    csv_path = args.csv_file

    if not csv_path.exists() or not csv_path.is_file():
        print(f"Error: file not found: {csv_path}", file=sys.stderr)
        return 1

    if args.use_pandas and pd is not None:
        summarize_with_pandas(csv_path)
    else:
        if args.use_pandas and pd is None:
            print("Warning: pandas is not installed, falling back to built-in CSV reader.\n")
        summarize_csv(csv_path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
