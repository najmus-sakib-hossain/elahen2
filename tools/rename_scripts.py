"""
Rename scripts according to a mapping file without breaking the repo.

Usage
-----
python tools/rename_scripts.py --map mapping.json --dry-run

Mapping JSON
------------
{
  "scripts/csv_clean_whitespace.py": "scripts/01_clean_whitespace.py",
  "scripts/csv_deduplicate.py": "scripts/02_deduplicate.py"
}

Notes
-----
- Creates parent directories as needed.
- Overwrites destination if it already exists (unless --no-overwrite).
- Prints a summary of renames.
"""

from __future__ import annotations
import argparse
import json
import os
import shutil
from typing import Dict, cast


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Rename scripts from a JSON mapping")
    p.add_argument("--map", required=True, help="Path to JSON mapping: src -> dst")
    p.add_argument("--no-overwrite", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    with open(args.map, "r", encoding="utf-8") as f:
        mapping = cast(Dict[str, str], json.load(f))

    summary: list[tuple[str, str, str]] = []
    for src, dst in mapping.items():
        src = os.path.normpath(src)
        dst = os.path.normpath(dst)
        if not os.path.exists(src):
            summary.append((src, dst, "missing"))
            print(f"[skip] missing: {src}")
            continue
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        if os.path.exists(dst) and args.no_overwrite:
            summary.append((src, dst, "exists"))
            print(f"[skip] exists: {dst}")
            continue
        print(f"rename: {src} -> {dst}")
        if not args.dry_run:
            shutil.move(src, dst)
        summary.append((src, dst, "renamed"))

    print("\nSummary:")
    for src, dst, status in summary:
        print(f"- {src} -> {dst} [{status}]")


if __name__ == "__main__":
    main()
