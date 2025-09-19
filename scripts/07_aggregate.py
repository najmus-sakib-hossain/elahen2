"""
Aggregate a CSV by grouping columns and computing aggregates.

Usage
-----
python scripts/csv_aggregate.py -i data/input.csv -o data/agg.csv \
    --group-by country --agg "count=*;sum=amount;avg=age"

Aggregations
------------
- count=*: count rows in group
- sum=column
- avg=column (mean)
- min=column
- max=column

Arguments
---------
--input/--output: CSV paths
--group-by: Comma-separated grouping columns
--agg: Semicolon-separated list of aggregates in form op=target
--delimiter/--quotechar: CSV options
"""

import argparse
import csv
from collections import defaultdict
from typing import Dict, List, Tuple


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Group and aggregate CSV rows")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--group-by", required=True, help="Comma-separated grouping columns")
    p.add_argument(
        "--agg",
        required=True,
        help="Semicolon-separated aggregates, e.g. sum=amount;count=*",
    )
    p.add_argument("-d", "--delimiter", default=",")
    p.add_argument("-q", "--quotechar", default='"')
    return p.parse_args()


def parse_aggs(spec: str) -> List[Tuple[str, str]]:
    parts = [p.strip() for p in spec.split(";") if p.strip()]
    out: List[Tuple[str, str]] = []
    for part in parts:
        if "=" not in part:
            raise ValueError(f"Invalid agg: {part}")
        op, target = [x.strip() for x in part.split("=", 1)]
        out.append((op.lower(), target))
    return out


def main() -> None:
    args = parse_args()
    group_cols = [g.strip() for g in args.group_by.split(",") if g.strip()]
    aggs = parse_aggs(args.agg)

    groups: Dict[Tuple[str, ...], Dict[str, List[float]]] = defaultdict(
        lambda: defaultdict(list)
    )
    counts: Dict[Tuple[str, ...], int] = defaultdict(int)

    with open(args.input, newline="", encoding="utf-8") as f_in:
        reader = csv.DictReader(
            f_in, delimiter=args.delimiter, quotechar=args.quotechar
        )
        for row in reader:
            key = tuple(row.get(g, "") for g in group_cols)
            counts[key] += 1
            for op, target in aggs:
                if op == "count":
                    continue
                try:
                    val = float(row.get(target, ""))
                except ValueError:
                    continue
                groups[key][target].append(val)

    # Prepare output fieldnames
    out_fields = list(group_cols)
    for op, target in aggs:
        if op == "count":
            out_fields.append("count")
        else:
            out_fields.append(f"{op}_{target}")

    with open(args.output, "w", newline="", encoding="utf-8") as f_out:
        writer = csv.DictWriter(
            f_out,
            fieldnames=out_fields,
            delimiter=args.delimiter,
            quotechar=args.quotechar,
        )
        writer.writeheader()
        for key in sorted(counts.keys()):
            row_out: Dict[str, str] = {col: key[i] for i, col in enumerate(group_cols)}
            for op, target in aggs:
                if op == "count":
                    row_out["count"] = str(counts[key])
                else:
                    values = groups[key].get(target, [])
                    if not values:
                        row_out[f"{op}_{target}"] = ""
                    elif op == "sum":
                        row_out[f"{op}_{target}"] = str(sum(values))
                    elif op == "avg":
                        row_out[f"{op}_{target}"] = str(sum(values) / len(values))
                    elif op == "min":
                        row_out[f"{op}_{target}"] = str(min(values))
                    elif op == "max":
                        row_out[f"{op}_{target}"] = str(max(values))
                    else:
                        raise ValueError(f"Unsupported op: {op}")
            writer.writerow(row_out)


if __name__ == "__main__":
    main()
