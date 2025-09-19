"""
Simple pipeline orchestrator for running a subset of data-processing scripts.

Config (JSON)
-------------
{
  "env": {"DATA": "data"},
  "run_dir": "runs/${DATE}",
  "steps": [
    {
      "name": "clean",
      "script": "scripts/csv_clean_whitespace.py",
      "args": ["-i", "${DATA}/users.csv", "-o", "${RUN}/users_clean.csv", "--strip", "--collapse-multi"]
    },
    {
      "name": "dedup",
      "script": "scripts/csv_deduplicate.py",
      "args": ["-i", "${RUN}/users_clean.csv", "-o", "${RUN}/users_dedup.csv", "-k", "id,email"]
    }
  ]
}

Usage
-----
python orchestrator.py --config pipeline.json [--only clean,dedup] [--dry-run]

Notes
-----
- Variable expansion supports ${VAR} using config.env and built-ins: DATE (YYYYmmdd-HHMMSS), RUN (resolved run_dir).
- Steps run sequentially; each step logs stdout/stderr to runs/<...>/<name>.log.
- Return code is non-zero if any selected step fails.
"""

from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import shlex
import subprocess
import sys
from typing import Dict, List, Any, cast


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Run a pipeline of scripts from a JSON config"
    )
    p.add_argument("--config", required=True, help="Path to pipeline JSON config")
    p.add_argument("--only", help="Comma-separated step names to run (subset)")
    p.add_argument(
        "--dry-run", action="store_true", help="Print commands without executing"
    )
    return p.parse_args()


def expand_vars(value: str, vars_map: Dict[str, str]) -> str:
    out = value
    for k, v in vars_map.items():
        out = out.replace(f"${{{k}}}", v)
    return out


def main() -> int:
    args = parse_args()
    with open(args.config, "r", encoding="utf-8") as f:
        cfg = cast(Dict[str, Any], json.load(f))

    now = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    env_cfg: Dict[str, str] = {k: str(v) for k, v in (cfg.get("env") or {}).items()}  # type: ignore
    run_dir_template = cfg.get("run_dir", "runs/${DATE}")
    vars_map = {"DATE": now}
    run_dir = expand_vars(run_dir_template, {**env_cfg, **vars_map})
    os.makedirs(run_dir, exist_ok=True)
    vars_map["RUN"] = run_dir
    vars_map = {**env_cfg, **vars_map}

    only: List[str] = []
    if args.only:
        only = [x.strip() for x in args.only.split(",") if x.strip()]

    steps: List[Dict[str, Any]] = cfg.get("steps", [])
    summary: List[Dict[str, Any]] = []
    any_failed = False

    for step in steps:
        name = step.get("name")
        if not name:
            continue
        if only and name not in only:
            continue
        script = expand_vars(step.get("script", ""), vars_map)
        raw_args: List[str] = [
            expand_vars(str(a), vars_map) for a in step.get("args", [])
        ]
        cmd = [sys.executable, script] + raw_args
        log_path = os.path.join(run_dir, f"{name}.log")
        print(f"[orchestrator] Running {name}: {' '.join(shlex.quote(c) for c in cmd)}")
        if args.dry_run:
            summary.append({"name": name, "cmd": cmd, "status": "dry-run"})
            continue
        with open(log_path, "w", encoding="utf-8") as logf:
            proc = subprocess.run(
                cmd, stdout=logf, stderr=subprocess.STDOUT, cwd=os.getcwd()
            )
            ok = proc.returncode == 0
            any_failed = any_failed or (not ok)
            summary.append(
                {
                    "name": name,
                    "cmd": cmd,
                    "returncode": proc.returncode,
                    "log": log_path,
                }
            )
            print(f"[orchestrator] {'OK' if ok else 'FAIL'} {name} -> log: {log_path}")

    with open(os.path.join(run_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return 1 if any_failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
