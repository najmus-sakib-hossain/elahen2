"""
Replace values in specified CSV columns based on simple mapping or regex.

Usage
-----
python scripts/csv_replace_values.py -i data/input.csv -o data/out.csv \
  --column country --map "USA=US;United States=US" --regex

Arguments
---------
--column (-c): Column to apply replacement (required)
--map: Semicolon-separated list of from=to pairs
--regex: Treat map left-hand sides as regex patterns
--multiple: Allow multiple columns separated by commas
"""

import argparse
import csv
import re
from typing import Dict, List, Tuple


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Replace values in CSV columns")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-c", "--column", required=True, help="Comma-separated column names")
    p.add_argument("--map", required=True, help="Semicolon-separated from=to pairs")
    p.add_argument("--regex", action="store_true")
    p.add_argument("-d", "--delimiter", default=",")
    p.add_argument("-q", "--quotechar", default='"')
    return p.parse_args()


def parse_map(spec: str) -> List[Tuple[str, str]]:
    pairs: List[Tuple[str, str]] = []
    for part in spec.split(";"):
        if not part.strip():
            continue
        if "=" not in part:
            raise ValueError(f"Bad mapping: {part}")
        a, b = part.split("=", 1)
        pairs.append((a, b))
    return pairs


def main() -> None:
    args = parse_args()
    cols = [c.strip() for c in args.column.split(",") if c.strip()]
    pairs = parse_map(args.map)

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
        if args.regex:
            compiled = [(re.compile(pat), repl) for pat, repl in pairs]
            for row in r:
                out = dict(row)
                for c in cols:
                    val = out.get(c, "")
                    for pat, repl in compiled:
                        val = pat.sub(repl, val)
                    out[c] = val
                w.writerow(out)
        else:
            mapping: Dict[str, str] = dict(pairs)
            for row in r:
                out = dict(row)
                for c in cols:
                    out[c] = mapping.get(out.get(c, ""), out.get(c, ""))
                w.writerow(out)


if __name__ == "__main__":
    main()
