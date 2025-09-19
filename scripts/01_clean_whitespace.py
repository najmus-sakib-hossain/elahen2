"""
Trim whitespace and normalize whitespace in CSV fields.

Usage
-----
python scripts/csv_clean_whitespace.py -i data/input.csv -o data/clean.csv \
    --strip --collapse-multi

Arguments
---------
--input/--output: CSV paths
--strip: Strip leading/trailing whitespace (default True)
--collapse-multi: Collapse internal runs of whitespace to single spaces
--lower/--upper: Optionally lowercase or uppercase selected columns (comma-separated)
--columns: Apply clean ops only to these columns (comma-separated). If omitted, applies to all.
"""

import argparse
import csv
import re
from typing import List, Optional, Set


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Clean whitespace in CSV fields")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--columns", help="Comma-separated columns to clean (default all)")
    p.add_argument("--strip", action="store_true", default=False)
    p.add_argument("--collapse-multi", action="store_true", default=False)
    p.add_argument("--lower", help="Comma-separated columns to lowercase")
    p.add_argument("--upper", help="Comma-separated columns to uppercase")
    p.add_argument("-d", "--delimiter", default=",")
    p.add_argument("-q", "--quotechar", default='"')
    return p.parse_args()


def main() -> None:
    args = parse_args()
    cols: Optional[List[str]] = (
        [c.strip() for c in args.columns.split(",") if c.strip()]
        if args.columns
        else None
    )
    lower_cols: Set[str] = (
        set(c.strip() for c in args.lower.split(",") if c.strip())
        if args.lower
        else set()
    )
    upper_cols: Set[str] = (
        set(c.strip() for c in args.upper.split(",") if c.strip())
        if args.upper
        else set()
    )

    with open(args.input, newline="", encoding="utf-8") as f_in, open(
        args.output, "w", newline="", encoding="utf-8"
    ) as f_out:
        r = csv.DictReader(f_in, delimiter=args.delimiter, quotechar=args.quotechar)
        if r.fieldnames is None:
            raise ValueError("Input CSV must have headers.")
        w = csv.DictWriter(
            f_out,
            fieldnames=r.fieldnames,
            delimiter=args.delimiter,
            quotechar=args.quotechar,
        )
        w.writeheader()
        for row in r:
            out = dict(row)
            targets = r.fieldnames if cols is None else cols
            for c in targets or []:
                val = out.get(c, "")
                if args.strip:
                    val = val.strip()
                if args.collapse_multi:
                    val = re.sub(r"\s+", " ", val)
                if c in lower_cols:
                    val = val.lower()
                if c in upper_cols:
                    val = val.upper()
                out[c] = val
            w.writerow(out)


if __name__ == "__main__":
    main()
