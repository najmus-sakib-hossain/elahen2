"""
Flatten nested JSON objects/arrays into a line-per-record JSON Lines file.

- If input is a JSON array -> iterates over elements.
- If input is JSON Lines -> processes each line.
- Nested dicts are flattened using dot-separated keys; arrays are indexed.

Usage
-----
python scripts/json_flatten.py -i data/input.json -o data/flat.jsonl --root users

Arguments
---------
--input/--output: Paths
--root: Optional path within the JSON (dot-separated) to start iteration when input is an array or object.
--lines-input: Treat input as JSON Lines (default auto-detect by first non-space char)
"""

import argparse
import json
from typing import Any, Dict, Iterable, Optional, cast, List


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Flatten nested JSON to JSON Lines")
    p.add_argument("-i", "--input", required=True)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--root", help="Dot path to root node in JSON to iterate over")
    p.add_argument("--lines-input", action="store_true")
    return p.parse_args()


def is_json_lines(path: str, forced: bool) -> bool:
    # Only treat as JSON Lines when explicitly forced.
    # Auto-detection is unreliable for objects; default to regular JSON.
    return bool(forced)


def iter_records(data: Any, root: Optional[str]) -> Iterable[Any]:
    node: Any = data
    if root:
        for part in root.split("."):
            if isinstance(node, dict):
                node = node.get(part)  # type: ignore
                if node is None:
                    return []
            else:
                return []
    if isinstance(node, list):
        return cast(List[Any], node)
    if isinstance(node, dict):
        return [node]
    return []


def flatten(prefix: str, obj: Any, out: Dict[str, Any]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():  # type: ignore
            key = f"{prefix}.{k}" if prefix else k  # type: ignore
            flatten(key, v, out)  # type: ignore
    elif isinstance(obj, list):
        for i, v in enumerate(obj):  # type: ignore
            key = f"{prefix}.{i}" if prefix else str(i)
            flatten(key, v, out)
    else:
        out[prefix] = obj


def main() -> None:
    args = parse_args()
    if is_json_lines(args.input, args.lines_input):
        with open(args.input, "r", encoding="utf-8") as f_in, open(
            args.output, "w", encoding="utf-8"
        ) as f_out:
            for line in f_in:
                if not line.strip():
                    continue
                obj = json.loads(line)
                flat: Dict[str, Any] = {}
                flatten("", obj, flat)
                f_out.write(json.dumps(flat, ensure_ascii=False) + "\n")
    else:
        with open(args.input, "r", encoding="utf-8") as f_in:
            data = json.load(f_in)
        with open(args.output, "w", encoding="utf-8") as f_out:
            records = iter_records(data, args.root)
            wrote_any = False
            for obj in records:
                flat: Dict[str, Any] = {}
                flatten("", obj, flat)
                f_out.write(json.dumps(flat, ensure_ascii=False) + "\n")
                wrote_any = True
            if not wrote_any:  # fall back to flattening the root object itself
                flat: Dict[str, Any] = {}
                flatten("", data, flat)
                f_out.write(json.dumps(flat, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
