
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

import joblib
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.meal_session import MealSession
from app.db.models.meal_item import MealItem
from app.db.models.food_item import FoodItem
from app.db.models.prediction_record import PredictionRecord

from app.schemas.prediction import PredictionResponse


router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"]
)

# Model location
BACKEND_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BACKEND_DIR / "models" / "food_leftover_model.pkl"

MODEL_VERSION = "foodsaver-v1"


def load_model():
    """Load the trained ML model."""

    if not MODEL_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Trained model not found. Run ml/train.py first."
        )

    try:
        return joblib.load(MODEL_PATH)
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Could not load trained model: {str(error)}"
        )


@router.post(
    "/meal/{meal_id}/generate",
    response_model=list[PredictionResponse]
)
def generate_predictions(
    meal_id: int,
    db: Session = Depends(get_db)
):
    # 1. Check whether meal exists
    meal = db.query(MealSession).filter(
        MealSession.id == meal_id
    ).first()

    if meal is None:
        raise HTTPException(
            status_code=404,
            detail="Meal session not found."
        )

    # 2. Fetch food items belonging to this meal
    meal_items = (
        db.query(MealItem, FoodItem)
        .join(
            FoodItem,
            MealItem.food_id == FoodItem.id
        )
        .filter(MealItem.meal_id == meal_id)
        .all()
    )

    if not meal_items:
        raise HTTPException(
            status_code=400,
            detail="No food items found for this meal."
        )

    # 3. Load trained model
    model = load_model()

    # 4. Prepare model input
    records = []

    for meal_item, food in meal_items:
        records.append({
            "food_name": food.name,
            "meal_type": meal.meal_type,
            "weekday": meal.meal_date.weekday(),
            "expected_attendance": meal.expected_attendance,
            "prepared_quantity": float(meal_item.prepared_quantity)
        })

    input_df = pd.DataFrame(records)

    # 5. Generate predictions
    try:
        raw_predictions = model.predict(input_df)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )

    # 6. Save predictions in database
    saved_predictions = []

    try:
        for (meal_item, food), prediction in zip(
            meal_items,
            raw_predictions
        ):
            prepared_quantity = Decimal(
                str(meal_item.prepared_quantity)
            )

            predicted_quantity = Decimal(
                str(float(prediction))
            )

            # Leftover cannot be negative or exceed prepared quantity
            predicted_quantity = max(
                Decimal("0"),
                min(predicted_quantity, prepared_quantity)
            )

            predicted_quantity = predicted_quantity.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            prediction_record = PredictionRecord(
                meal_item_id=meal_item.id,
                predicted_leftover=predicted_quantity,
                model_version=MODEL_VERSION
            )

            db.add(prediction_record)
            saved_predictions.append(prediction_record)

        db.commit()

        for record in saved_predictions:
            db.refresh(record)

        return saved_predictions

    except Exception:
        db.rollback()
        raise


@router.get(
    "/meal/{meal_id}",
    response_model=list[PredictionResponse]
)
def get_predictions_by_meal(
    meal_id: int,
    db: Session = Depends(get_db)
):
    # Check meal existence
    meal = db.query(MealSession).filter(
        MealSession.id == meal_id
    ).first()

    if meal is None:
        raise HTTPException(
            status_code=404,
            detail="Meal session not found."
        )

    # Retrieve prediction history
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
