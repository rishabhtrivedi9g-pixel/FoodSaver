# FoodSaver
FoodSaver is an AI-powered food surplus prediction and redistribution system designed to reduce food waste in hostel messes. Built using Python, FastAPI, MySQL, and Machine Learning, it predicts leftover food quantities and helps manage surplus verification and redistribution to recipients.

**AI-Powered Food Surplus Prediction and Redistribution System**

## Overview

FoodSaver is a backend-focused application designed to reduce food waste in hostel messes by predicting food leftovers and supporting the redistribution of safe surplus food.

It combines machine learning with a REST API and a relational database to create a data-driven food management workflow.

## Features

- Food item and meal session management
- Synthetic historical data generation
- Exploratory Data Analysis (EDA)
- Machine learning-based leftover prediction
- Prediction history tracking
- Surplus listing and safety verification
- Recipient management
- Food redistribution tracking

## Tech Stack

- Python
- FastAPI
- MySQL
- SQLAlchemy
- Pandas
- NumPy
- Scikit-learn
- Pydantic

## Machine Learning Workflow

1. Generate and prepare historical meal data.
2. Perform exploratory data analysis.
3. Train a baseline regression model.
4. Evaluate model performance.
5. Integrate predictions into the FastAPI backend.

**Note:** The current model is trained using synthetic data. Real-world accuracy has not yet been established.

## Project Status

Phase 1: Core backend and baseline ML integration.

Phase 2: Analytics, authentication, testing, dashboard and deployment.

## Running Locally

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Configure your local database credentials in a `.env` file.
5. Start the FastAPI server.

```bash
uvicorn app.main:app --reload
```

API documentation:

`http://127.0.0.1:8000/docs`

## Future Improvements

- Real hostel data integration
- Improved ML models
- Analytics dashboard
- Role-based authentication
- Docker deployment

## Disclaimer

FoodSaver is an experimental prototype. ML predictions are estimates, not guarantees of actual leftovers or food safety. Human verification is required before redistribution.
