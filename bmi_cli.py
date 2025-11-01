
"""
BMI Calculator - Command Line (Beginner Version)

Features:
- Prompts user for weight (kg) and height (m or cm)
- Validates inputs and handles simple mistakes
- Computes BMI and classifies by WHO categories
- Prints a friendly summary
"""
from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class BmiResult:
    bmi: float
    category: str

def compute_bmi(weight_kg: float, height_m: float) -> float:
    """Return BMI rounded to 2 decimals."""
    if weight_kg <= 0 or height_m <= 0:
        raise ValueError("Weight and height must be positive numbers.")
    return round(weight_kg / (height_m ** 2), 2)

def categorize_bmi(bmi: float) -> str:
    """WHO classification."""
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    if bmi < 35:
        return "Obesity Class I"
    if bmi < 40:
        return "Obesity Class II"
    return "Obesity Class III"

def parse_height_to_meters(h: float) -> float:
    """
    Accept height in meters or centimeters. If value > 3, we assume centimeters.
    Examples: 1.75 -> 1.75 m; 175 -> 1.75 m
    """
    return h / 100.0 if h > 3 else h

def main() -> None:
    print("=== BMI Calculator ===")
    print("Tip: Enter height like 1.75 (m) or 175 (cm). Weight must be in kg.\n")
    while True:
        try:
            w = float(input("Weight (kg): ").strip())
            h_raw = float(input("Height (m or cm): ").strip())
            h = parse_height_to_meters(h_raw)
            bmi = compute_bmi(w, h)
            cat = categorize_bmi(bmi)
            print(f"\nYour BMI is {bmi:.2f} -> {cat}")
            break
        except ValueError as e:
            print(f"Input error: {e}. Please try again.\n")

if __name__ == "__main__":
    main()
