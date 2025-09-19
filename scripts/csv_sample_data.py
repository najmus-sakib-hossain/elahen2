"""
Generate small CSV/JSON sample data for smoke tests.
Not part of deliverables; used to verify scripts locally.
"""

import csv
import json
import os


def main():
    os.makedirs("data", exist_ok=True)
    with open("data/users.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "email", "age", "country", "amount"])
        w.writerow(["1", " Alice  ", "alice@example.com", "30", "US", "10.5"])
        w.writerow(["2", "Bob", "bob@example.com", "17", "US", "20"])
        w.writerow(["2", "Bob", "bob@example.com", "17", "US", "20"])
        w.writerow(["3", "Carla", "carla@example.com", "25", "CA", "15"])
    with open("data/extra.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "segment"])
        w.writerow(["1", "A"])
        w.writerow(["3", "B"])
    with open("data/nested.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "users": [{"id": 1, "tags": ["x", "y"]}, {"id": 2, "tags": []}],
                "meta": {"source": "gen"},
            },
            f,
        )


if __name__ == "__main__":
    main()
