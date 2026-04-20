from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class FoodBase(BaseModel):
    name_en: str = Field(..., min_length=2, max_length=200, description="Food name in English")
    name_ar: str = Field(..., min_length=2, max_length=200, description="Food name in Arabic")
    category: str = Field(default="Other", description="Food category")
    calories_per_100g: float = Field(..., ge=0, le=10000, description="Calories per 100g")
    protein_g_per_100g: float = Field(default=0.0, ge=0, description="Protein grams per 100g")
    carbs_g_per_100g: float = Field(default=0.0, ge=0, description="Carbohydrates grams per 100g")
    fat_g_per_100g: float = Field(default=0.0, ge=0, description="Fat grams per 100g")
    fiber_g_per_100g: Optional[float] = Field(default=0.0, ge=0, description="Fiber grams per 100g")
    sugar_g_per_100g: Optional[float] = Field(default=0.0, ge=0, description="Sugar grams per 100g")
    sodium_mg_per_100g: Optional[float] = Field(default=0.0, ge=0, description="Sodium mg per 100g")
    source: str = Field(default="Custom", description="Data source: USDA, Egyptian, Custom")
    is_cooked: bool = Field(default=True, description="Whether values are for cooked food")

    @field_validator("source")
    @classmethod
    def validate_source(cls, v: str) -> str:
        allowed = {"USDA", "Egyptian", "Custom"}
        if v not in allowed:
            raise ValueError(f"Source must be one of {allowed}")
        return v


class FoodCreate(FoodBase):
    pass


class FoodUpdate(BaseModel):
    name_en: Optional[str] = Field(None, min_length=2, max_length=200)
    name_ar: Optional[str] = Field(None, min_length=2, max_length=200)
    category: Optional[str] = None
    calories_per_100g: Optional[float] = Field(None, ge=0)
    protein_g_per_100g: Optional[float] = Field(None, ge=0)
    carbs_g_per_100g: Optional[float] = Field(None, ge=0)
    fat_g_per_100g: Optional[float] = Field(None, ge=0)
    fiber_g_per_100g: Optional[float] = Field(None, ge=0)
    sugar_g_per_100g: Optional[float] = Field(None, ge=0)
    sodium_mg_per_100g: Optional[float] = Field(None, ge=0)
    source: Optional[str] = None
    is_cooked: Optional[bool] = None


class FoodResponse(FoodBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FoodSearchResult(BaseModel):
    food: FoodResponse
    score: float = Field(..., description="Fuzzy match score 0-100")

    model_config = {"from_attributes": True}
