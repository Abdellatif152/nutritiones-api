from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, func
from sqlalchemy.orm import Mapped, mapped_column
from app.db.database import Base


class MealLog(Base):
    __tablename__ = "meal_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    raw_text: Mapped[str] = mapped_column(String(2000), nullable=False)
    parsed_items: Mapped[dict] = mapped_column(JSON, nullable=True)
    total_calories: Mapped[float] = mapped_column(Float, nullable=True)
    total_protein_g: Mapped[float] = mapped_column(Float, nullable=True)
    total_carbs_g: Mapped[float] = mapped_column(Float, nullable=True)
    total_fat_g: Mapped[float] = mapped_column(Float, nullable=True)
    total_fiber_g: Mapped[float] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(String(500), nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        return f"<MealLog id={self.id} calories={self.total_calories}>"
