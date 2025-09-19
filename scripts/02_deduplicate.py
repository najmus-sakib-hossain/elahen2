"""
Deduplicate a CSV by key columns, keeping first or last occurrence.

Usage
-----
python scripts/csv_deduplicate.py -i data/input.csv -o data/dedup.csv \
    --keys id,email --keep first

Arguments
---------
--input (-i): Path to input CSV.
--output (-o): Path to output CSV.
--keys (-k): Comma-separated list of column names used as a deduplication key.
--keep: Strategy: 'first' (default) or 'last'.
--delimiter/--quotechar: CSV options.
"""

import argparse
import csv
from typing import List, Tuple, Dict


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Deduplicate CSV rows by key columns")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-k", "--keys", required=True, help="Comma-separated key columns")
    p.add_argument("--keep", choices=["first", "last"], default="first")
    p.add_argument("-d", "--delimiter", default=",")
    p.add_argument("-q", "--quotechar", default='"')
    return p.parse_args()


def main() -> None:
    args = parse_args()
    keys: List[str] = [k.strip() for k in args.keys.split(",") if k.strip()]
    seen: Dict[Tuple[str, ...], Dict[str, str]] = {}

    with open(args.input, newline="", encoding="utf-8") as f_in:
        reader = csv.DictReader(
            f_in, delimiter=args.delimiter, quotechar=args.quotechar
        )
        if reader.fieldnames is None:
            raise ValueError("Input CSV must have headers.")
        fieldnames: List[str] = list(reader.fieldnames)
        for row in reader:
            key = tuple(row.get(k, "") for k in keys)
            if args.keep == "first" and key in seen:
                continue
            seen[key] = row

    with open(args.output, "w", newline="", encoding="utf-8") as f_out:
        writer = csv.DictWriter(
            f_out,
            fieldnames=fieldnames,
            delimiter=args.delimiter,
            quotechar=args.quotechar,
        )
        writer.writeheader()
        for row in seen.values():
            writer.writerow(row)


if __name__ == "__main__":
    main()
