"""
Select and reorder columns from a CSV.

Usage
-----
python scripts/csv_select_columns.py -i data/input.csv -o data/selected.csv \
    --columns id,name,email

Arguments
---------
--input (-i): Input CSV path.
--output (-o): Output CSV path.
--columns (-c): Comma-separated list of columns to keep, in output order.
--delimiter (-d) / --quotechar (-q): CSV options.
"""

import argparse
import csv
from typing import List


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Select and reorder CSV columns")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument(
        "-c", "--columns", required=True, help="Comma-separated column names"
    )
    p.add_argument("-d", "--delimiter", default=",")
    p.add_argument("-q", "--quotechar", default='"')
    return p.parse_args()


def main() -> None:
    args = parse_args()
    columns: List[str] = [c.strip() for c in args.columns.split(",") if c.strip()]
    with open(args.input, newline="", encoding="utf-8") as f_in, open(
        args.output, "w", newline="", encoding="utf-8"
    ) as f_out:
        reader = csv.DictReader(
            f_in, delimiter=args.delimiter, quotechar=args.quotechar
        )
        writer = csv.DictWriter(
            f_out,
            fieldnames=columns,
            delimiter=args.delimiter,
            quotechar=args.quotechar,
        )
        writer.writeheader()
        for row in reader:
            out = {c: row.get(c, "") for c in columns}
            writer.writerow(out)


if __name__ == "__main__":
    main()
