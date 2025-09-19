"""
Task 1: Create a file and append user-provided content.

Steps
-----
1) Ask the user for a filename (user includes the extension).
2) Create a file with that name if it doesn't exist.
3) Ask for content from the user.
4) Append the entered content to the file.

Run Example
-----------
python assignments/task1_create_and_append.py
"""

from __future__ import annotations
import os


def main() -> None:
    filename = input("Enter a filename (with extension): ").strip()
    if not filename:
        print("No filename provided.")
        return
    dirname = os.path.dirname(filename)
    if dirname:
        os.makedirs(dirname, exist_ok=True)
    if not os.path.exists(filename):
        open(filename, "a", encoding="utf-8").close()
        print(f"Created file: {filename}")
    content = input("Enter content to append: ")
    with open(filename, "a", encoding="utf-8") as f:
        f.write(content + "\n")
    print(f"Appended content to {filename}")


if __name__ == "__main__":
    main()
