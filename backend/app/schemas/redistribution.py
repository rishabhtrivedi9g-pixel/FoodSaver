
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class RedistributionCreate(BaseModel):
    recipient_id: int = Field(gt=0)

    quantity_distributed: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    notes: str | None = Field(
        default=None,
        max_length=500
    )


class RedistributionResponse(BaseModel):
    id: int
    surplus_listing_id: int
    recipient_id: int
    quantity_distributed: Decimal
    status: str
    notes: str | None
    distributed_at: datetime

    model_config = ConfigDict(from_attributes=True)
