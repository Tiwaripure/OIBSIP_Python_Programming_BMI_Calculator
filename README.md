# BMI Calculator Project (Beginner + Advanced)

This package contains two ready-to-run Python programs that match your slide's brief.

## 1) Beginner – Command Line
**File:** `bmi_cli.py`  
Run:
```bash
python bmi_cli.py
```
Enter weight in **kg** and height either in **meters** (e.g. `1.75`) or **centimeters** (e.g. `175`). The script validates input, computes BMI, and displays the WHO category.

## 2) Advanced – Tkinter GUI Tracker
**File:** `bmi_gui.py`  
Run:
```bash
python bmi_gui.py
```
What you get:
- GUI inputs for **Name**, **Weight (kg)**, and **Height (m or cm)**
- Data is stored in `bmi_data.csv` for multiple users
- A **table** of past entries, **min/avg/max** stats, and an embedded **BMI trend** chart
- WHO classification with clear messages

### Requirements
- Python 3.8+
- `matplotlib` (for the chart in the GUI)
  ```bash
  pip install matplotlib
  ```

### Notes
- Height input is flexible: values > 3 are treated as centimeters.
- Data file is created on first run if missing.
- You can filter the chart/stats by typing/selecting a user name at the top.

Enjoy!
