from fastapi import FastAPI
from app.api.routes.health import router as health_router
from app.api.routes.foods import router as foods_router
from app.api.routes.meals import router as meals_router
from app.db.database import Base,engine
from app.db.models import FoodItem,MealSession,MealItem,PredictionRecord
from app.api.routes.mealitems import router as meal_items_router
from app.api.routes.predictions import router as predictions_router
from app.api.predictions import router as predictions_router
from app.api.surplus import router as surplus_router
from app.api.recipients import router as recipients_router
from app.api.redistribution import router as redistribution_router

Base.metadata.create_all(bind=engine)
app=FastAPI(
    title="FoodSaver API",
    description="Hostel food Waste Prediction and redistribution system",
    version="1.0.0"
)
app.include_router(health_router)
app.include_router(foods_router,prefix="/api/v1")
app.include_router(meals_router,prefix="/api/v1")
app.include_router(meal_items_router, prefix="/api/v1")
app.include_router(predictions_router, prefix="/api/v1")
app.include_router(predictions_router,prefix="/api/v1")
app.include_router(surplus_router, prefix="/api/v1")
app.include_router(recipients_router, prefix="/api/v1")
app.include_router(redistribution_router, prefix="/api/v1")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)