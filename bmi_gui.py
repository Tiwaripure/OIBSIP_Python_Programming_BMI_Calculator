
"""
BMI Tracker - Tkinter GUI (Advanced Version)

Features:
- Tkinter GUI with inputs for Name, Weight (kg), Height (m or cm)
- Real-time validation and clear error messages
- Stores entries in a CSV file (bmi_data.csv) for multiple users
- Shows user history table and a BMI trend chart embedded via matplotlib
- Basic statistics (min/avg/max) for the selected user
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict

import tkinter as tk
from tkinter import ttk, messagebox

# Matplotlib for charts (install if needed: pip install matplotlib)
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

DATA_FILE = "bmi_data.csv"

@dataclass
class Record:
    timestamp: str
    name: str
    weight_kg: float
    height_m: float
    bmi: float
    category: str

def compute_bmi(weight_kg: float, height_m: float) -> float:
    if weight_kg <= 0 or height_m <= 0:
        raise ValueError("Weight and height must be positive numbers.")
    return round(weight_kg / (height_m ** 2), 2)

def categorize_bmi(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    if bmi < 35:
        return "Obesity I"
    if bmi < 40:
        return "Obesity II"
    return "Obesity III"

def parse_height_to_meters(h: float) -> float:
    return h / 100.0 if h > 3 else h

def ensure_data_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "name", "weight_kg", "height_m", "bmi", "category"])

def read_records() -> List[Record]:
    ensure_data_file()
    out: List[Record] = []
    with open(DATA_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                out.append(Record(
                    timestamp=row["timestamp"],
                    name=row["name"],
                    weight_kg=float(row["weight_kg"]),
                    height_m=float(row["height_m"]),
                    bmi=float(row["bmi"]),
                    category=row["category"],
                ))
            except Exception:
                # skip bad rows
                continue
    return out

def write_record(rec: Record) -> None:
    ensure_data_file()
    with open(DATA_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([rec.timestamp, rec.name, rec.weight_kg, rec.height_m, rec.bmi, rec.category])

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BMI Tracker")
        self.geometry("900x600")
        self.minsize(900, 600)

        self.records = read_records()
        self.user_var = tk.StringVar()
        self.weight_var = tk.StringVar()
        self.height_var = tk.StringVar()

        self._build_ui()
        self._refresh_users()
        self._refresh_table()
        self._refresh_stats_and_chart()

    def _build_ui(self):
        # Top input frame
        top = ttk.Frame(self, padding=10)
        top.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(top, text="Name:").grid(row=0, column=0, sticky="w", padx=(0,5))
        self.name_entry = ttk.Combobox(top, textvariable=self.user_var, values=[], width=20)
        self.name_entry.grid(row=0, column=1, sticky="w")
        self.name_entry.set("Guest")

        ttk.Label(top, text="Weight (kg):").grid(row=0, column=2, sticky="w", padx=(15,5))
        ttk.Entry(top, textvariable=self.weight_var, width=12).grid(row=0, column=3, sticky="w")

        ttk.Label(top, text="Height (m or cm):").grid(row=0, column=4, sticky="w", padx=(15,5))
        ttk.Entry(top, textvariable=self.height_var, width=12).grid(row=0, column=5, sticky="w")

        ttk.Button(top, text="Add Entry", command=self.on_add).grid(row=0, column=6, padx=10)
        ttk.Button(top, text="Clear", command=self.on_clear).grid(row=0, column=7)

        # Middle: table + stats
        middle = ttk.Frame(self, padding=(10,0,10,10))
        middle.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Table
        self.tree = ttk.Treeview(middle, columns=("ts", "name", "w", "h", "bmi", "cat"), show="headings")
        self.tree.heading("ts", text="Timestamp")
        self.tree.heading("name", text="Name")
        self.tree.heading("w", text="Weight (kg)")
        self.tree.heading("h", text="Height (m)")
        self.tree.heading("bmi", text="BMI")
        self.tree.heading("cat", text="Category")

        self.tree.column("ts", width=150)
        self.tree.column("name", width=120)
        self.tree.column("w", width=100, anchor="e")
        self.tree.column("h", width=100, anchor="e")
        self.tree.column("bmi", width=80, anchor="e")
        self.tree.column("cat", width=120)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ttk.Scrollbar(middle, orient="vertical", command=self.tree.yview).pack(side=tk.LEFT, fill=tk.Y)
        self.tree.configure(yscrollcommand=lambda *args: self._on_scroll(*args))

        # Stats + chart
        right = ttk.Frame(middle, padding=(10,0))
        right.pack(side=tk.LEFT, fill=tk.BOTH)

        self.stats_lbl = ttk.Label(right, text="Stats: -", justify="left")
        self.stats_lbl.pack(anchor="nw", pady=(0,8))

        # Chart area
        fig = Figure(figsize=(4.2, 3), dpi=100)
        self.ax = fig.add_subplot(111)
        self.ax.set_title("BMI Trend")
        self.ax.set_xlabel("Entry #")
        self.ax.set_ylabel("BMI")
        self.canvas = FigureCanvasTkAgg(fig, master=right)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)

        bottom = ttk.Frame(self, padding=10)
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        ttk.Button(bottom, text="Refresh", command=self.on_refresh).pack(side=tk.RIGHT)

        for child in top.winfo_children():
            child.grid_configure(pady=2)

    def _on_scroll(self, *args):
        self.tree.yview(*args)

    def _refresh_users(self):
        names = sorted({r.name for r in self.records}) if self.records else []
        self.name_entry["values"] = names

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in self.records:
            self.tree.insert("", "end", values=(r.timestamp, r.name, f"{r.weight_kg:.2f}", f"{r.height_m:.3f}", f"{r.bmi:.2f}", r.category))

    def _refresh_stats_and_chart(self):
        # Filter by selected user (if exists), otherwise show all
        name = self.user_var.get().strip()
        if name and any(r.name == name for r in self.records):
            data = [r for r in self.records if r.name == name]
        else:
            data = list(self.records)

        if not data:
            self.stats_lbl.configure(text="Stats: (no data)")
            self.ax.clear()
            self.ax.set_title("BMI Trend")
            self.ax.set_xlabel("Entry #")
            self.ax.set_ylabel("BMI")
            self.canvas.draw()
            return

        bmis = [r.bmi for r in data]
        avg = sum(bmis) / len(bmis)
        s = f"Stats for {'user ' + name if name else 'all users'}\n" \
            f"Count: {len(bmis)}  |  Min: {min(bmis):.2f}  |  Avg: {avg:.2f}  |  Max: {max(bmis):.2f}"
        self.stats_lbl.configure(text=s)

        # Draw chart
        self.ax.clear()
        self.ax.plot(range(1, len(bmis) + 1), bmis, marker="o")
        self.ax.set_title("BMI Trend")
        self.ax.set_xlabel("Entry #")
        self.ax.set_ylabel("BMI")
        self.canvas.draw()

    def on_add(self):
        try:
            name = self.user_var.get().strip() or "Guest"
            w = float(self.weight_var.get())
            h_raw = float(self.height_var.get())
            h = parse_height_to_meters(h_raw)
            bmi = compute_bmi(w, h)
            cat = categorize_bmi(bmi)
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return

        rec = Record(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            name=name,
            weight_kg=w,
            height_m=h,
            bmi=bmi,
            category=cat,
        )
        write_record(rec)
        self.records.append(rec)
        self._refresh_users()
        self._refresh_table()
        self._refresh_stats_and_chart()
        messagebox.showinfo("Added", f"BMI {bmi:.2f} -> {cat} saved for {name}.")

    def on_clear(self):
        self.weight_var.set("")
        self.height_var.set("")

    def on_refresh(self):
        self.records = read_records()
        self._refresh_users()
        self._refresh_table()
        self._refresh_stats_and_chart()

if __name__ == "__main__":
    App().mainloop()
