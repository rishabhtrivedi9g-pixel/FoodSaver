
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.surplus_listing import SurplusListing
from app.db.models.recipient_partner import RecipientPartner
from app.db.models.redistribution_record import RedistributionRecord

from app.schemas.redistribution import (
    RedistributionCreate,
    RedistributionResponse
)


router = APIRouter(
    prefix="/redistribution",
    tags=["Redistribution"]
)


@router.post(
    "/listing/{listing_id}",
    response_model=RedistributionResponse
)
def distribute_listing(
    listing_id: int,
    data: RedistributionCreate,
    db: Session = Depends(get_db)
):
    try:
        listing = db.query(SurplusListing).filter(
            SurplusListing.id == listing_id
        ).with_for_update().first()

        if listing is None:
            raise HTTPException(
                status_code=404,
                detail="Surplus listing not found."
            )

        if listing.status != "available" or not listing.safety_verified:
            raise HTTPException(
                status_code=400,
                detail="Surplus is not verified and available."
            )

        recipient = db.query(RecipientPartner).filter(
            RecipientPartner.id == data.recipient_id,
            RecipientPartner.is_active == True
        ).first()

        if recipient is None:
            raise HTTPException(
                status_code=404,
                detail="Active recipient not found."
            )

        quantity = data.quantity_distributed

        if quantity > Decimal(str(listing.quantity_remaining)):
            raise HTTPException(
                status_code=400,
                detail="Requested quantity exceeds remaining surplus."
            )

        listing.quantity_remaining = (
            Decimal(str(listing.quantity_remaining)) - quantity
        )

        if listing.quantity_remaining == 0:
            listing.status = "exhausted"

        record = RedistributionRecord(
            surplus_listing_id=listing.id,
            recipient_id=recipient.id,
            quantity_distributed=quantity,
            status="completed",
            notes=data.notes
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return record

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


@router.get(
    "/listing/{listing_id}",
    response_model=list[RedistributionResponse]
)
def get_redistribution_history(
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

    return (
        db.query(RedistributionRecord)
        .filter(
            RedistributionRecord.surplus_listing_id == listing_id
        )
        .order_by(RedistributionRecord.distributed_at.desc())
        .all()
    )
