"""
Unit converter: maps various units/portions to grams.
Supports Arabic and English unit names.
"""
from typing import Dict, Optional
from loguru import logger

# Unit → approximate grams
UNIT_TO_GRAMS: Dict[str, float] = {
    # Weight
    "g": 1.0,
    "gram": 1.0,
    "grams": 1.0,
    "جرام": 1.0,
    "جم": 1.0,
    "غرام": 1.0,
    "غم": 1.0,
    "kg": 1000.0,
    "kilogram": 1000.0,
    "كيلو": 1000.0,
    "كيلوجرام": 1000.0,
    "oz": 28.35,
    "ounce": 28.35,
    "lb": 453.6,
    "pound": 453.6,
    # Volume → approximate grams (water density assumption or common food)
    "cup": 240.0,
    "cups": 240.0,
    "كوب": 240.0,
    "أكواب": 240.0,
    "tbsp": 15.0,
    "tablespoon": 15.0,
    "ملعقة كبيرة": 15.0,
    "ملعقة_كبيرة": 15.0,
    "tsp": 5.0,
    "teaspoon": 5.0,
    "ملعقة صغيرة": 5.0,
    "ملعقة_صغيرة": 5.0,
    "ml": 1.0,
    "milliliter": 1.0,
    "مل": 1.0,
    "l": 1000.0,
    "liter": 1000.0,
    "لتر": 1000.0,
    # Pieces / Portions
    "piece": 100.0,
    "pieces": 100.0,
    "قطعة": 100.0,
    "حبة": 100.0,
    "حبات": 100.0,
    "egg": 55.0,
    "eggs": 55.0,
    "بيضة": 55.0,
    "بيض": 55.0,
    "slice": 30.0,
    "slices": 30.0,
    "شريحة": 80.0,
    "plate": 300.0,
    "طبق": 300.0,
    "bowl": 250.0,
    "وعاء": 250.0,
    "loaf": 400.0,
    "رغيف": 100.0,
    "عيش": 100.0,
    "خبزة": 100.0,
    "handful": 30.0,
    "حفنة": 30.0,
    "serving": 100.0,
    "portion": 100.0,
    "وجبة": 100.0,
    "حصة": 100.0,
    "can": 400.0,
    "علبة": 400.0,
}

# Food-specific portion overrides (food_keyword → {unit: grams})
FOOD_SPECIFIC_PORTIONS: Dict[str, Dict[str, float]] = {
    "egg": {"piece": 55.0, "بيضة": 55.0, "حبة": 55.0},
    "بيض": {"piece": 55.0, "بيضة": 55.0, "حبة": 55.0},
    "rice": {"cup": 185.0, "كوب": 185.0},
    "رز": {"كوب": 185.0, "cup": 185.0},
    "bread": {"slice": 30.0, "رغيف": 100.0},
    "خبز": {"رغيف": 100.0, "عيش": 100.0},
    "milk": {"cup": 240.0, "كوب": 240.0},
    "لبن": {"كوب": 240.0, "cup": 240.0},
    "chicken breast": {"piece": 150.0, "قطعة": 150.0},
    "صدر دجاج": {"قطعة": 150.0},
}


def convert_to_grams(quantity: float, unit: str, food_name: str = "") -> float:
    """Convert a quantity + unit + optional food name to grams."""
    unit_lower = unit.lower().strip()

    # Check food-specific override first
    for food_key, overrides in FOOD_SPECIFIC_PORTIONS.items():
        if food_key in food_name.lower():
            if unit_lower in overrides:
                grams = quantity * overrides[unit_lower]
                logger.debug(f"Food-specific conversion: {quantity} {unit} {food_name} → {grams}g")
                return grams

    # Generic lookup
    factor = UNIT_TO_GRAMS.get(unit_lower)
    if factor is None:
        # Try partial match
        for key, val in UNIT_TO_GRAMS.items():
            if key in unit_lower or unit_lower in key:
                factor = val
                break

    if factor is None:
        logger.warning(f"Unknown unit '{unit}', defaulting to 100g")
        factor = 100.0

    grams = quantity * factor
    logger.debug(f"Unit conversion: {quantity} {unit} → {grams}g")
    return grams
