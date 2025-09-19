"""
Filter rows in a CSV based on a simple expression.

Usage
-----
python scripts/csv_filter_rows.py --input data/input.csv --output data/filtered.csv \
    --where "int(age) > 18 and country == 'US'"

Arguments
---------
--input (-i): Path to input CSV file.
--output (-o): Path to output CSV file.
--where (-w): Python expression evaluated per row with columns available as variables.
              Prefer pure expressions, e.g. "int(age) >= 0 and status == 'active'".
--delimiter (-d): CSV delimiter (default ',').
--quotechar (-q): CSV quote character (default '"').

Notes
-----
- Uses Python's eval on a restricted dictionary; only the row's values and builtins like int/float/len are provided.
- All field values are strings by default; cast as needed (e.g., int(age)).
- Writes header and preserves column order.
"""

from __future__ import annotations
import argparse
import csv
from typing import Dict, Any

SAFE_GLOBALS: Dict[str, Dict[str, Any]] = {
    "__builtins__": {
        "abs": abs,
        "min": min,
        "max": max,
        "sum": sum,
        "len": len,
        "int": int,
        "float": float,
        "str": str,
        "bool": bool,
        "round": round,
    }
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Filter rows in a CSV using a boolean expression."
    )
    p.add_argument("-i", "--input", required=True, help="Input CSV path")
    p.add_argument("-o", "--output", required=True, help="Output CSV path")
    p.add_argument(
        "-w", "--where", required=True, help="Boolean expression to evaluate per row"
    )
    p.add_argument("-d", "--delimiter", default=",", help="CSV delimiter (default ,)")
    p.add_argument(
        "-q", "--quotechar", default='"', help='CSV quote character (default ")'
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    with open(args.input, newline="", encoding="utf-8") as f_in, open(
        args.output, "w", newline="", encoding="utf-8"
    ) as f_out:
        reader = csv.DictReader(
            f_in, delimiter=args.delimiter, quotechar=args.quotechar
        )
        if reader.fieldnames is None:
            raise ValueError("Input CSV must have headers.")
        writer = csv.DictWriter(
            f_out,
            fieldnames=reader.fieldnames,
            delimiter=args.delimiter,
            quotechar=args.quotechar,
        )
        writer.writeheader()
        expr = args.where
        for row in reader:
            # Provide both direct keys and a 'row' mapping
            env: Dict[str, Any] = {k: v for k, v in row.items()}
            env["row"] = row
            if eval(expr, SAFE_GLOBALS, env):  # noqa: S307 (controlled, limited builtins)
                writer.writerow(row)


if __name__ == "__main__":
    main()
