from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.prediction_record import PredictionRecord
from app.schemas.prediction import PredictionCreate,PredictionResponse
from app.db.models.meal_session import MealSession
from app.db.models.meal_item import MealItem
from app.db.models.meal_item import MealItem

router=APIRouter(prefix='/predictions',tags=['predictions'])
@router.post(
    "/",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_prediction(
    prediction: PredictionCreate,
    db: Session = Depends(get_db)):
    # Check whether the meal item exists
    meal_item = db.query(MealItem).filter(
        MealItem.id == prediction.meal_item_id
    ).first()
    if not meal_item:
        raise HTTPException(
            status_code=404,
            detail="Meal item not found."
        )
    # Create prediction record
    new_prediction = PredictionRecord(
        meal_item_id=prediction.meal_item_id,
        predicted_leftover=prediction.predicted_leftover,
        model_version=prediction.model_version
    )
    db.add(new_prediction)
    db.commit()
    db.refresh(new_prediction)
    return new_prediction
@router.get(
    "/meal/{meal_id}",
    response_model=list[PredictionResponse]
)
def get_meal_predictions(
    meal_id: int,
    db: Session = Depends(get_db)
):
    # Check whether meal exists
    meal = db.query(MealSession).filter(
        MealSession.id == meal_id
    ).first()

    if not meal:
        raise HTTPException(
            status_code=404,
            detail="Meal session not found."
        )

    # Fetch predictions through MealItem
    predictions = (
        db.query(PredictionRecord)
        .join(
            MealItem,
            PredictionRecord.meal_item_id == MealItem.id
        )
        .filter(MealItem.meal_id == meal_id)
        .order_by(PredictionRecord.created_at.desc())
        .all()
    )

    return predictions