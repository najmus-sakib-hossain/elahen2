"""
Task 3: Simple class exercise with Color.

Requirements
------------
1) Create a class called Color.
2) Code 1 constructor that requires 2 parameters.
3) Code 2 properties/attributes of the class.
4) Code a toString method that summarizes the properties of the class.
5) Instantiate one Color object below the class definition.
6) Using formatted printing, output the two properties of the object.
7) Output the summary of the object.

Run Example
-----------
python assignments/task3_color_class.py
"""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Color:
    name: str
    hex_code: str

    def toString(self) -> str:
        return f"Color(name={self.name}, hex_code={self.hex_code})"


sample = Color(name="Cerulean", hex_code="#007BA7")

if __name__ == "__main__":
    print(f"Name: {sample.name}")
    print(f"Hex:  {sample.hex_code}")
    print(sample.toString())
