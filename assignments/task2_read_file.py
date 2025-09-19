"""
Task 2: Prompt for a filename and try to read it.

Steps
-----
1) Ask the user for a filename.
2) TRY to open the file for reading.
3) Output an error message if the file is not found.
4) If found, output its contents.

Run Example
-----------
python assignments/task2_read_file.py
"""

from __future__ import annotations


def main() -> None:
    filename = input("Enter a filename to read: ").strip()
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = f.read()
        print("--- File Contents Start ---")
        print(data)
        print("--- File Contents End ---")
    except FileNotFoundError:
        print(f"Error: File not found -> {filename}")
    except OSError as ex:
        print(f"Error opening file '{filename}': {ex}")


if __name__ == "__main__":
    main()
