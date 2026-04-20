from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ParsedFoodItem(BaseModel):
    raw_text: str = Field(..., description="Original text fragment")
    food_name: str = Field(..., description="Identified food name")
    quantity: float = Field(..., description="Amount")
    unit: str = Field(..., description="Unit: g, kg, piece, egg, cup, tbsp, plate...")
    quantity_in_grams: float = Field(..., description="Converted quantity in grams")
    matched_food_id: Optional[int] = None
    matched_food_name_en: Optional[str] = None
    matched_food_name_ar: Optional[str] = None
    match_score: Optional[float] = None
    calories: float = Field(default=0.0)
    protein_g: float = Field(default=0.0)
    carbs_g: float = Field(default=0.0)
    fat_g: float = Field(default=0.0)
    fiber_g: float = Field(default=0.0)
    sugar_g: float = Field(default=0.0)
    sodium_mg: float = Field(default=0.0)


class MacroPercentages(BaseModel):
    protein_pct: float = Field(..., description="Protein % of total calories")
    carbs_pct: float = Field(..., description="Carbs % of total calories")
    fat_pct: float = Field(..., description="Fat % of total calories")


class NutritionTotals(BaseModel):
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    total_fiber_g: float
    total_sugar_g: float
    total_sodium_mg: float
    macro_percentages: MacroPercentages


class NutritionCalculationRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=2000, description="Free text meal description in Arabic or English")
    save_log: bool = Field(default=False, description="Whether to save this as a meal log")
    notes: Optional[str] = Field(None, max_length=500)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "text": "100 جرام رز مصري، 2 بيضة مسلوقة، 150 جرام لحم مفروم، كوب لبن",
                    "save_log": True,
                    "notes": "وجبة غداء"
                }
            ]
        }
    }


class NutritionCalculationResponse(BaseModel):
    original_text: str
    parsed_items: List[ParsedFoodItem]
    totals: NutritionTotals
    meal_log_id: Optional[int] = None
    warnings: List[str] = Field(default_factory=list)
    unmatched_items: List[str] = Field(default_factory=list)


class DirectNutritionRequest(BaseModel):
    food_id: int
    quantity_grams: float = Field(..., gt=0, description="Amount in grams")


class DirectNutritionResponse(BaseModel):
    food: Dict[str, Any]
    quantity_grams: float
    nutrition: Dict[str, float]
    macro_percentages: MacroPercentages
