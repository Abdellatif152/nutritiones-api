from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


class MealLogResponse(BaseModel):
    id: int
    raw_text: str
    parsed_items: Optional[List[Any]] = None
    total_calories: Optional[float] = None
    total_protein_g: Optional[float] = None
    total_carbs_g: Optional[float] = None
    total_fat_g: Optional[float] = None
    total_fiber_g: Optional[float] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MealLogListResponse(BaseModel):
    items: List[MealLogResponse]
    total: int
    page: int
    per_page: int
