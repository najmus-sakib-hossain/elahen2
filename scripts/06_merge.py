"""
Merge (left join) two CSV files on one or more key columns.

Usage
-----
python scripts/csv_merge.py --left data/a.csv --right data/b.csv \
    --on id --output data/merged.csv --suffixes _A _B

Arguments
---------
--left: Left CSV path
--right: Right CSV path
--on: Comma-separated join key columns (must exist in both)
--output (-o): Output CSV path
--how: Join type: left (default), inner, outer
--suffixes: Two suffixes for overlapping non-key columns from left/right (default _x _y)
--delimiter/--quotechar: CSV options (applied to both files)
"""

import argparse
import csv
from typing import Dict, List, Tuple


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Join two CSV files on keys")
    p.add_argument("--left", required=True)
    p.add_argument("--right", required=True)
    p.add_argument("--on", required=True, help="Comma-separated join keys")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--how", choices=["left", "inner", "outer"], default="left")
    p.add_argument("--suffixes", nargs=2, default=["_x", "_y"])
    p.add_argument("-d", "--delimiter", default=",")
    p.add_argument("-q", "--quotechar", default='"')
    return p.parse_args()


def load_csv(
    path: str, delimiter: str, quotechar: str
) -> Tuple[List[str], List[Dict[str, str]]]:
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f, delimiter=delimiter, quotechar=quotechar)
        rows = list(r)
        fieldnames = list(r.fieldnames or [])
        return fieldnames, rows


def main() -> None:
    args = parse_args()
    keys = [k.strip() for k in args.on.split(",") if k.strip()]

    left_fields, left_rows = load_csv(args.left, args.delimiter, args.quotechar)
    right_fields, right_rows = load_csv(args.right, args.delimiter, args.quotechar)

    left_index: Dict[Tuple[str, ...], List[Dict[str, str]]] = {}
    for row in left_rows:
        key = tuple(row.get(k, "") for k in keys)
        left_index.setdefault(key, []).append(row)

    right_index: Dict[Tuple[str, ...], List[Dict[str, str]]] = {}
    for row in right_rows:
        key = tuple(row.get(k, "") for k in keys)
        right_index.setdefault(key, []).append(row)

    # Prepare output fields
    out_fields: List[str] = []
    out_fields.extend(keys)
    left_only = [c for c in left_fields if c not in keys]
    right_only = [c for c in right_fields if c not in keys]
    for c in left_only:
        out_fields.append(c)
    for c in right_only:
        if c in left_only:
            out_fields.append(c + args.suffixes[1])
        else:
            out_fields.append(c)

    with open(args.output, "w", newline="", encoding="utf-8") as f_out:
        w = csv.DictWriter(
            f_out,
            fieldnames=out_fields,
            delimiter=args.delimiter,
            quotechar=args.quotechar,
        )
        w.writeheader()

        all_keys: set[Tuple[str, ...]] = set()
        if args.how in ("left", "inner", "outer"):
            all_keys.update(left_index.keys())
        if args.how in ("inner", "outer"):
            all_keys.update(right_index.keys())

        for key in sorted(all_keys):
            lrows: List[Dict[str, str]] = left_index.get(key, [])
            rrows: List[Dict[str, str]] = right_index.get(key, [])
            if args.how == "inner" and (not lrows or not rrows):
                continue
            if args.how == "left" and not lrows:
                continue
            if not lrows:
                lrows = [{}]
            if not rrows:
                rrows = [{}]
            for left_row in lrows:
                for right_row in rrows:
                    out: Dict[str, str] = {k: key[i] for i, k in enumerate(keys)}
                    for c in left_only:
                        out[c] = left_row.get(c, "")
                    for c in right_only:
                        val = right_row.get(c, "")
                        if c in left_only:
                            out[c + args.suffixes[1]] = val
                        else:
                            out[c] = val
                    w.writerow(out)


if __name__ == "__main__":
    main()
