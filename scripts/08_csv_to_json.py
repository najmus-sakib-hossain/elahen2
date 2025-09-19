"""
Convert a CSV file to JSON array or JSON Lines.

Usage
-----
python scripts/csv_to_json.py -i data/input.csv -o data/output.json --lines

Arguments
---------
--input/--output: Paths
--lines: When set, writes JSON Lines (one JSON object per line). Otherwise writes a JSON array.
--indent: Indentation for array output (default 2)
--delimiter/--quotechar: CSV options
"""

import argparse
import csv
import json


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Convert CSV to JSON")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--lines", action="store_true")
    p.add_argument("--indent", type=int, default=2)
    p.add_argument("-d", "--delimiter", default=",")
    p.add_argument("-q", "--quotechar", default='"')
    return p.parse_args()


def main() -> None:
    args = parse_args()
    with open(args.input, newline="", encoding="utf-8") as f_in:
        reader = csv.DictReader(
            f_in, delimiter=args.delimiter, quotechar=args.quotechar
        )
        rows = list(reader)

    if args.lines:
        with open(args.output, "w", encoding="utf-8") as f_out:
            for row in rows:
                f_out.write(json.dumps(row, ensure_ascii=False) + "\n")
    else:
        with open(args.output, "w", encoding="utf-8") as f_out:
            json.dump(rows, f_out, ensure_ascii=False, indent=args.indent)


if __name__ == "__main__":
    main()
