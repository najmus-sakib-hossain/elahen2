Data Processing Scripts
=======================

This repo provides 8+ standalone Python 3 scripts, each handling one small, composable data-processing task. They are isolated for easy reuse and maintenance, use only the Python standard library, and read/write CSV or JSON as specified.

Quick Start
-----------

1. Python: 3.8+ (no external dependencies)
1. Optional: generate sample data for smoke tests

```bash
python tools/sample_data.py
```

1. Run the scripts below as needed. Input/output paths are always required; defaults are minimal and predictable.

Suggested Execution Order
-------------------------

- Clean → Deduplicate → Replace values → Filter → Select columns → Merge → Aggregate → Export/Flatten

Scripts Overview
----------------

- csv_clean_whitespace.py: Trim/collapse whitespace; optional case transforms.
- csv_deduplicate.py: Drop duplicates by key columns (keep first/last).
- csv_replace_values.py: Map or regex-replace values in specific columns.
- csv_filter_rows.py: Keep rows matching a boolean expression (safe eval scope).
- csv_select_columns.py: Choose and reorder columns.
- csv_merge.py: Join two CSVs on keys (left/inner/outer).
- csv_aggregate.py: Group by columns and compute aggregates (count/sum/avg/min/max).
- csv_to_json.py: Convert CSV to JSON array or JSON Lines.
- json_flatten.py: Flatten nested JSON/JSONL to JSON Lines with dotted paths.

Usage Examples
--------------

Note: Quoting varies by shell. With Git Bash (bash.exe on Windows), prefer single quotes. With PowerShell/cmd, use double quotes.

1. Clean whitespace

```bash
python scripts/01_clean_whitespace.py -i examples/data/users.csv -o runs/demo/users_clean.csv --strip --collapse-multi
```

1. Deduplicate by id+email

```bash
python scripts/02_deduplicate.py -i runs/demo/users_clean.csv -o runs/demo/users_dedup.csv -k id,email --keep first
```

1. Normalize country names

```bash
python scripts/03_replace_values.py -i runs/demo/users_dedup.csv -o runs/demo/users_norm.csv -c country --map 'United States=US;USA=US'
```

1. Filter adults in US

```bash
python scripts/04_filter_rows.py -i runs/demo/users_norm.csv -o runs/demo/users_filtered.csv -w 'int(age) >= 18 and country == "US"'
```

1. Select columns

```bash
python scripts/05_select_columns.py -i runs/demo/users_filtered.csv -o runs/demo/users_selected.csv -c id,name,email,country,amount
```

1. Merge with a lookup table

```bash
python scripts/06_merge.py --left runs/demo/users_selected.csv --right examples/data/extra.csv --on id -o runs/demo/users_merged.csv --how left --suffixes _L _R
```

1. Aggregate by country

```bash
python scripts/07_aggregate.py -i runs/demo/users_dedup.csv -o runs/demo/agg_by_country.csv --group-by country --agg 'count=*;sum=amount;avg=age'
```

1. CSV to JSON (array or JSONL)

```bash
python scripts/08_csv_to_json.py -i runs/demo/users_selected.csv -o runs/demo/users.json      # JSON array
python scripts/08_csv_to_json.py -i runs/demo/users_selected.csv -o runs/demo/users.jsonl --lines  # JSON Lines
```

1. Flatten nested JSON

```bash
python scripts/09_json_flatten.py -i examples/data/nested.json -o runs/demo/flat.jsonl --root users
```

Docstrings
----------

Each script starts with a concise docstring that lists arguments, input/output expectations, and a small example. Open any file under `scripts/` to see details.

Dependencies
------------

- External libraries: none (standard library only)
- Python version: 3.8+

Notes & Safety
--------------

- csv_filter_rows.py evaluates expressions in a restricted context exposing only row values and a small set of safe builtins (e.g., int, float, len). Avoid untrusted expressions.

Acceptance
----------

The scripts have been smoke-tested with the generated sample data under `data/`. You can validate with your own datasets; each script should execute without errors given valid inputs and produce deterministic outputs.

Assignments (Interactive)
-------------------------

These fulfill the three tasks shown in the attached brief. Each is a standalone Python script:

- Task 1: `assignments/task1_create_and_append.py`
  - Prompts for a filename and content; creates the file if missing and appends the content.
  - Run: `python assignments/task1_create_and_append.py`

- Task 2: `assignments/task2_read_file.py`
  - Prompts for a filename; tries to read and print contents, or prints an error if not found.
  - Run: `python assignments/task2_read_file.py`

- Task 3: `assignments/task3_color_class.py`
  - Defines a `Color` class with 2 properties and a `toString` summary, instantiates one object, prints properties and summary.
  - Run: `python assignments/task3_color_class.py`

Orchestrator
 ------------

- Config-driven runner: `orchestrator.py`
- Example config: `pipeline.example.json`

 Run examples

 ```bash
 python orchestrator.py --config pipeline.example.json --dry-run
 python orchestrator.py --config pipeline.example.json --only clean,select
 ```

 Config schema

- `env`: key/value pairs available as variables
- `run_dir`: output folder, can use `${DATE}`; we also set `${RUN}` to the resolved run dir
- `steps[]`: `{ name, script, args[] }`, where each string in `args` can reference `${VAR}`

Renaming Helper
 ---------------

 If you want script filenames to match your exact task titles, use:

 ```bash
 python tools/rename_scripts.py --map mapping.json --dry-run
 ```

 Where `mapping.json` looks like:

 ```json
 {
  "scripts/csv_clean_whitespace.py": "scripts/01_clean_whitespace.py",
  "scripts/csv_deduplicate.py": "scripts/02_deduplicate.py"
 }
 ```

Tests
 -----

 Minimal tests are included using the stdlib test runner.

 ```bash
 python -m unittest -v
 ```

Quick Recap
 ------------------

- Orchestrator: `orchestrator.py` + `pipeline.example.json`
- Scripts: under `scripts/` (standalone, docstrings included)
- Interactive assignments: under `assignments/`
- Optional renaming: `mapping.example.json` + `tools/rename_scripts.py`
- Tests: `python -m unittest -v`
- Requirements: `requirements.txt` (stdlib only)

 ```bash
 # Optional: rename scripts to match exact titles
 python tools/rename_scripts.py --map mapping.example.json --dry-run
 python tools/rename_scripts.py --map mapping.example.json

 # Generate sample data and run an example pipeline
 python tools/sample_data.py
 python orchestrator.py --config pipeline.example.json --only clean,dedup,filter,select,aggregate
 ```
