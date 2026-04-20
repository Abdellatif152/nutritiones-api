from sqlalchemy import Column, Integer, String, Float, Boolean, Enum as SAEnum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.database import Base
import enum


class FoodSource(str, enum.Enum):
    USDA = "USDA"
    EGYPTIAN = "Egyptian"
    CUSTOM = "Custom"


class FoodCategory(str, enum.Enum):
    GRAINS = "Grains"
    LEGUMES = "Legumes"
    MEAT = "Meat"
    POULTRY = "Poultry"
    SEAFOOD = "Seafood"
    DAIRY = "Dairy"
    EGGS = "Eggs"
    VEGETABLES = "Vegetables"
    FRUITS = "Fruits"
    NUTS = "Nuts"
    OILS = "Oils"
    SWEETS = "Sweets"
    BEVERAGES = "Beverages"
    FAST_FOOD = "FastFood"
    OTHER = "Other"


class Food(Base):
    __tablename__ = "foods"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    name_ar: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, default=FoodCategory.OTHER.value)
    calories_per_100g: Mapped[float] = mapped_column(Float, nullable=False)
    protein_g_per_100g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    carbs_g_per_100g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fat_g_per_100g: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fiber_g_per_100g: Mapped[float] = mapped_column(Float, nullable=True, default=0.0)
    sugar_g_per_100g: Mapped[float] = mapped_column(Float, nullable=True, default=0.0)
    sodium_mg_per_100g: Mapped[float] = mapped_column(Float, nullable=True, default=0.0)
    source: Mapped[str] = mapped_column(String(20), nullable=False, default=FoodSource.CUSTOM.value)
    is_cooked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self) -> str:
        return f"<Food id={self.id} name_en={self.name_en} name_ar={self.name_ar}>"
