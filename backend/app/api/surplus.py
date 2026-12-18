
from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.meal_item import MealItem
from app.db.models.surplus_listing import SurplusListing

from app.schemas.surplus import (
    SurplusCreate,
    SurplusResponse,
    SafetyVerification
)


router = APIRouter(
    prefix="/surplus",
    tags=["Surplus Management"]
)


@router.post(
    "/",
    response_model=SurplusResponse
)
def create_surplus(
    data: SurplusCreate,
    db: Session = Depends(get_db)
):
    # Find the meal item
    meal_item = db.query(MealItem).filter(
        MealItem.id == data.meal_item_id
    ).first()

    if meal_item is None:
        raise HTTPException(
            status_code=404,
            detail="Meal item not found."
        )

    # Actual leftover must have been recorded
    if meal_item.actual_leftover is None:
        raise HTTPException(
            status_code=400,
            detail="Actual leftover has not been recorded yet."
        )

    # Listing cannot exceed actual leftover
    if data.quantity_available > Decimal(
        str(meal_item.actual_leftover)
    ):
        raise HTTPException(
            status_code=400,
            detail="Listing quantity exceeds actual leftover."
        )

    # Prevent duplicate listing
    existing = db.query(SurplusListing).filter(
        SurplusListing.meal_item_id == data.meal_item_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="A surplus listing already exists for this meal item."
        )

    listing = SurplusListing(
        meal_item_id=data.meal_item_id,
        quantity_available=data.quantity_available,
        quantity_remaining=data.quantity_available,
        status="pending_verification",
        safety_verified=False
    )

    try:
        db.add(listing)
        db.commit()
        db.refresh(listing)
        return listing

    except Exception:
        db.rollback()
        raise


@router.patch(
    "/{listing_id}/verify",
    response_model=SurplusResponse
)
def verify_surplus(
    listing_id: int,
    data: SafetyVerification,
    db: Session = Depends(get_db)
):
    listing = db.query(SurplusListing).filter(
        SurplusListing.id == listing_id
    ).with_for_update().first()

    if listing is None:
        raise HTTPException(
            status_code=404,
            detail="Surplus listing not found."
        )

    if listing.status != "pending_verification":
        raise HTTPException(
            status_code=400,
            detail="This listing is not awaiting verification."
        )

    listing.verified_by = data.verified_by
    listing.safety_notes = data.safety_notes
    listing.verified_at = datetime.utcnow()

    if data.approved:
        listing.safety_verified = True
        listing.status = "available"
    else:
        listing.safety_verified = False
        listing.status = "rejected"

    try:
        db.commit()
        db.refresh(listing)
        return listing

    except Exception:
        db.rollback()
        raise


@router.get(
    "/",
    response_model=list[SurplusResponse]
)
def get_all_surplus(
    db: Session = Depends(get_db)
):
    return (
        db.query(SurplusListing)
        .order_by(SurplusListing.created_at.desc())
        .all()
    )


@router.get(
    "/{listing_id}",
    response_model=SurplusResponse
)
def get_surplus(
    listing_id: int,
    db: Session = Depends(get_db)
):
    listing = db.query(SurplusListing).filter(
        SurplusListing.id == listing_id
    ).first()

    if listing is None:
        raise HTTPException(
            status_code=404,
            detail="Surplus listing not found."
        )

    return listing
