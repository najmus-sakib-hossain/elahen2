"""
Generate minimal example data under examples/data for pipeline demos.
"""

import csv
import json
import os


def main() -> None:
    base = os.path.join("examples", "data")
    os.makedirs(base, exist_ok=True)
    users = os.path.join(base, "users.csv")
    with open(users, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "email", "age", "country", "amount"])
        w.writerow(["1", " Alice  ", "alice@example.com", "30", "US", "10.5"])
        w.writerow(["2", "Bob", "bob@example.com", "17", "US", "20"])  # underage
        w.writerow(["2", "Bob", "bob@example.com", "17", "US", "20"])  # duplicate
        w.writerow(
            ["3", "Carla", "carla@example.com", "25", "CA", "15"]
        )  # other country

    nested = os.path.join(base, "nested.json")
    with open(nested, "w", encoding="utf-8") as f:
        json.dump({"users": [{"id": 1, "tags": ["x", "y"]}, {"id": 2, "tags": []}]}, f)


if __name__ == "__main__":
    main()
