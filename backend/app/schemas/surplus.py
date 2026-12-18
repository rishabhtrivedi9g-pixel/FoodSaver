
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class SurplusCreate(BaseModel):
    meal_item_id: int = Field(gt=0)

    quantity_available: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )


class SafetyVerification(BaseModel):
    approved: bool

    verified_by: str = Field(
        min_length=2,
        max_length=120
    )

    safety_notes: str | None = Field(
        default=None,
        max_length=500
    )


class SurplusResponse(BaseModel):
    id: int
    meal_item_id: int
    quantity_available: Decimal
    quantity_remaining: Decimal
    status: str
    safety_verified: bool
    verified_by: str | None
    safety_notes: str | None
    verified_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
