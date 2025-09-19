import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Optional, Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"


def run(*args: str, cwd: Optional[Path] = None) -> Any:
    proc = subprocess.run([sys.executable, *args], cwd=cwd or REPO_ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError(f"Command failed: {' '.join(args)}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
    return proc


class TestScripts(unittest.TestCase):
    def test_clean_dedup_select(self):
        with TemporaryDirectory() as d:
            tmp = Path(d)
            src = tmp / "users.csv"
            with src.open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["id", "name", "email", "age", "country", "amount"])
                w.writerow(["1", " Alice  ", "alice@example.com", "30", "US", "10.5"])
                w.writerow(
                    ["1", " Alice  ", "alice@example.com", "30", "US", "10.5"]
                )  # duplicate
                w.writerow(
                    ["2", "Bob", "bob@example.com", "17", "US", "20"]
                )  # underage

            clean = tmp / "users_clean.csv"
            dedup = tmp / "users_dedup.csv"
            selected = tmp / "users_selected.csv"

            run(
                str(SCRIPTS / "01_clean_whitespace.py"),
                "-i",
                str(src),
                "-o",
                str(clean),
                "--strip",
                "--collapse-multi",
            )
            run(
                str(SCRIPTS / "02_deduplicate.py"),
                "-i",
                str(clean),
                "-o",
                str(dedup),
                "-k",
                "id,email",
            )
            run(
                str(SCRIPTS / "05_select_columns.py"),
                "-i",
                str(dedup),
                "-o",
                str(selected),
                "-c",
                "id,name,email",
            )

            with selected.open("r", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["name"].strip(), "Alice")

    def test_csv_to_json_and_flatten(self):
        with TemporaryDirectory() as d:
            tmp = Path(d)
            src = tmp / "items.csv"
            with src.open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["id", "payload"])
                w.writerow(["1", '{"a": 1}'])
                w.writerow(["2", '{"a": 2}'])

            js = tmp / "out.json"
            run(str(SCRIPTS / "08_csv_to_json.py"), "-i", str(src), "-o", str(js))
            data = json.loads(js.read_text(encoding="utf-8"))
            self.assertIsInstance(data, list)
            self.assertEqual(len(data), 2)

            nested = tmp / "nested.json"
            nested.write_text(
                json.dumps({"users": [{"id": 1, "tags": ["x", "y"]}]}), encoding="utf-8"
            )
            flat = tmp / "flat.jsonl"
            run(
                str(SCRIPTS / "09_json_flatten.py"),
                "-i",
                str(nested),
                "-o",
                str(flat),
                "--root",
                "users",
            )
            lines = [
                json.loads(line)
                for line in flat.read_text(encoding="utf-8").splitlines()
                if line
            ]
            self.assertTrue(lines)
            self.assertTrue(any("tags.0" in item for item in lines))


if __name__ == "__main__":
    unittest.main(verbosity=2)
