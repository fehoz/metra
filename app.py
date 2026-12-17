#!/usr/bin/env python3
"""metra - a unit converter for length, mass, temperature, volume and speed."""
import json
import os
import sys
import tkinter as tk
from tkinter import ttk

NAME = "metra"

# factor = how many base units (m, kg, L, m/s) one of this unit equals
UNITS = {
    "Length": {"millimetre": 0.001, "centimetre": 0.01, "metre": 1.0, "kilometre": 1000.0,
               "inch": 0.0254, "foot": 0.3048, "yard": 0.9144, "mile": 1609.344},
    "Mass": {"milligram": 1e-6, "gram": 0.001, "kilogram": 1.0, "tonne": 1000.0,
             "ounce": 0.028349523125, "pound": 0.45359237, "stone": 6.35029318},
    "Volume": {"millilitre": 0.001, "litre": 1.0, "cubic metre": 1000.0,
               "teaspoon (US)": 0.00492892159375, "tablespoon (US)": 0.01478676478125,
               "cup (US)": 0.2365882365, "pint (US)": 0.473176473,
               "gallon (US)": 3.785411784, "gallon (UK)": 4.54609},
    "Speed": {"metre/second": 1.0, "kilometre/hour": 1000 / 3600, "mile/hour": 0.44704,
              "knot": 1852 / 3600, "foot/second": 0.3048},
    "Temperature": {"Celsius": None, "Fahrenheit": None, "Kelvin": None},
}


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def to_celsius(v, unit):
    if unit == "Fahrenheit":
        return (v - 32) * 5 / 9
    if unit == "Kelvin":
        return v - 273.15
    return v


def from_celsius(c, unit):
    if unit == "Fahrenheit":
        return c * 9 / 5 + 32
    if unit == "Kelvin":
        return c + 273.15
    return c


def convert(value, category, src, dst):
    """Convert value between units of one category. Raises ValueError on impossible input."""
    if category == "Temperature":
        c = to_celsius(value, src)
        if c < -273.15 - 1e-9:
            raise ValueError("below absolute zero")
        return from_celsius(c, dst)
    table = UNITS[category]
    return value * table[src] / table[dst]


def pretty(x):
    if x == 0:
        return "0"
    if abs(x) >= 1e12 or abs(x) < 1e-6:
        return "%.6e" % x
    return ("%.8f" % x).rstrip("0").rstrip(".") if abs(x) < 1000 else ("%.6f" % x).rstrip("0").rstrip(".")


class Metra:
    def __init__(self, root):
        self.root = root
        root.title("metra")
        root.minsize(420, 300)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.prefs = self.load()

        top = tk.Frame(root)
        top.pack(fill="x", padx=14, pady=(14, 6))
        tk.Label(top, text="Category").pack(side="left")
        self.cat = ttk.Combobox(top, values=list(UNITS), state="readonly", width=14)
        self.cat.pack(side="left", padx=6)
        self.cat.bind("<<ComboboxSelected>>", lambda e: self.on_category())

        grid = tk.Frame(root)
        grid.pack(fill="x", padx=14, pady=8)
        self.value = tk.StringVar(value="1")
        self.value.trace_add("write", lambda *a: self.update())
        self.entry = tk.Entry(grid, textvariable=self.value, font=("Helvetica", 18), width=14)
        self.entry.grid(row=0, column=0, padx=(0, 8))
        self.src = ttk.Combobox(grid, state="readonly", width=18)
        self.src.grid(row=0, column=1)
        self.out = tk.StringVar()
        tk.Label(grid, textvariable=self.out, font=("Helvetica", 18, "bold"), anchor="w", width=14,
                 relief="sunken").grid(row=1, column=0, padx=(0, 8), pady=10)
        self.dst = ttk.Combobox(grid, state="readonly", width=18)
        self.dst.grid(row=1, column=1)
        for cb in (self.src, self.dst):
            cb.bind("<<ComboboxSelected>>", lambda e: self.update())

        row = tk.Frame(root)
        row.pack(fill="x", padx=14)
        tk.Button(row, text="Swap (Ctrl+S)", command=self.swap).pack(side="left")
        tk.Button(row, text="Copy result (Ctrl+C)", command=self.copy).pack(side="left", padx=6)
        self.msg = tk.StringVar()
        tk.Label(root, textvariable=self.msg, fg="#a33", anchor="w").pack(fill="x", padx=14, pady=8)

        self.table = tk.Text(root, height=8, state="disabled", font=("Courier", 11), bg="#f6f6f6")
        self.table.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        root.bind("<Control-s>", lambda e: self.swap())
        root.bind("<Control-c>", lambda e: self.copy() if e.widget is not self.entry else None)
        root.bind("<Control-Key-1>", lambda e: self.pick(0))
        root.bind("<Control-Key-2>", lambda e: self.pick(1))
        root.bind("<Control-Key-3>", lambda e: self.pick(2))
        root.bind("<Control-Key-4>", lambda e: self.pick(3))
        root.bind("<Control-Key-5>", lambda e: self.pick(4))
        root.bind("<Control-q>", lambda e: self.quit())

        start = self.prefs.get("category")
        self.cat.set(start if start in UNITS else "Length")
        self.on_category(restore=True)
        self.entry.focus_set()
        self.entry.select_range(0, "end")

    def pick(self, i):
        self.cat.set(list(UNITS)[i])
        self.on_category()

    def on_category(self, restore=False):
        names = list(UNITS[self.cat.get()])
        for cb in (self.src, self.dst):
            cb.config(values=names)
        saved = self.prefs.get("units", {}).get(self.cat.get(), [])
        if restore and len(saved) == 2 and all(s in names for s in saved):
            self.src.set(saved[0])
            self.dst.set(saved[1])
        else:
            self.src.set(names[0])
            self.dst.set(names[min(1, len(names) - 1)])
        self.update()

    def parse(self):
        text = self.value.get().strip().replace(",", ".")
        if not text:
            return None
        return float(text)

    def update(self):
        self.msg.set("")
        try:
            v = self.parse()
            if v is None:
                self.out.set("")
                self.fill_table(None)
                return
            if v != v or v in (float("inf"), float("-inf")):
                raise ValueError("not a finite number")
            self.out.set(pretty(convert(v, self.cat.get(), self.src.get(), self.dst.get())))
            self.fill_table(v)
        except ValueError as exc:
            self.out.set("")
            self.fill_table(None)
            text = str(exc)
            self.msg.set("Cannot convert: " + (text if "absolute" in text or "finite" in text else "enter a number"))

    def fill_table(self, v):
        self.table.config(state="normal")
        self.table.delete("1.0", "end")
        if v is not None:
            for u in UNITS[self.cat.get()]:
                try:
                    self.table.insert("end", "%-18s %s\n" % (u, pretty(convert(v, self.cat.get(), self.src.get(), u))))
                except (ValueError, OverflowError):
                    pass
        self.table.config(state="disabled")

    def swap(self):
        a, b = self.src.get(), self.dst.get()
        self.src.set(b)
        self.dst.set(a)
        self.update()

    def copy(self):
        if self.out.get():
            self.root.clipboard_clear()
            self.root.clipboard_append(self.out.get())
            self.msg.set("")

    def path(self):
        return os.path.join(config_dir(), "prefs.json")

    def load(self):
        try:
            with open(self.path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def quit(self):
        units = self.prefs.get("units", {})
        units[self.cat.get()] = [self.src.get(), self.dst.get()]
        try:
            with open(self.path(), "w", encoding="utf-8") as fh:
                json.dump({"category": self.cat.get(), "units": units}, fh, indent=2)
        except OSError:
            pass
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Metra(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
