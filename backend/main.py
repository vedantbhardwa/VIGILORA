from typing import Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session

from database import get_db
from models import Crime

from prediction_model import (
    load_model,
    predict_crime
)
from model_evaluation import evaluate_model
from insights import generate_insights
# ============================================================
# CREATE FASTAPI APP
# ============================================================

app = FastAPI(
    title="VIGILORA API",
    description=(
        "AI-Driven Crime Analytics & "
        "Visualization Platform"
    ),
    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ============================================================
# LOAD AI PREDICTION MODEL
# ============================================================

prediction_model = None

try:

    prediction_model = load_model()

    print(
        "✅ Crime prediction model loaded successfully."
    )

except FileNotFoundError:

    print(
        "⚠️ Prediction model not found."
    )

    print(
        "Run prediction_model.py first."
    )


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "project": "VIGILORA",

        "message": (
            "AI-Driven Crime Analytics "
            "& Visualization Platform"
        ),

        "status": "running",

        "version": "1.0.0"
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",

        "project": "VIGILORA",

        "prediction_model":
            prediction_model is not None
    }


# ============================================================
# GET ALL CRIMES
# ============================================================

@app.get("/crimes")
def get_crimes(

    crime_type: Optional[str] = None,

    area: Optional[str] = None,

    db: Session = Depends(get_db)

):

    query = db.query(Crime)


    # --------------------------------------------------------
    # FILTER BY CRIME TYPE
    # --------------------------------------------------------

    if crime_type:

        query = query.filter(
            Crime.crime_type == crime_type
        )


    # --------------------------------------------------------
    # FILTER BY AREA
    # --------------------------------------------------------

    if area:

        query = query.filter(
            Crime.area == area
        )


    return query.all()


# ============================================================
# AI CRIME PATTERN PREDICTION
# ============================================================

@app.get("/prediction")
def get_prediction(

    crime_type: str,

    area: str,

    hour: int,

    day_of_week: int,

    month: int,

    year: int

):

    # --------------------------------------------------------
    # CHECK MODEL
    # --------------------------------------------------------

    if prediction_model is None:

        raise HTTPException(

            status_code=503,

            detail=(
                "Prediction model is not available. "
                "Run prediction_model.py first."
            )

        )


    # --------------------------------------------------------
    # VALIDATE HOUR
    # --------------------------------------------------------

    if hour < 0 or hour > 23:

        raise HTTPException(

            status_code=400,

            detail=(
                "hour must be between 0 and 23."
            )

        )


    # --------------------------------------------------------
    # VALIDATE DAY
    # --------------------------------------------------------

    if day_of_week < 0 or day_of_week > 6:

        raise HTTPException(

            status_code=400,

            detail=(
                "day_of_week must be between 0 and 6."
            )

        )


    # --------------------------------------------------------
    # VALIDATE MONTH
    # --------------------------------------------------------

    if month < 1 or month > 12:

        raise HTTPException(

            status_code=400,

            detail=(
                "month must be between 1 and 12."
            )

        )


    # --------------------------------------------------------
    # VALIDATE YEAR
    # --------------------------------------------------------

    if year < 1900 or year > 2100:

        raise HTTPException(

            status_code=400,

            detail=(
                "year must be between 1900 and 2100."
            )

        )


    # --------------------------------------------------------
    # RUN MODEL
    # --------------------------------------------------------

    try:

        prediction = predict_crime(

            prediction_model,

            crime_type=crime_type,

            area=area,

            hour=hour,

            day_of_week=day_of_week,

            month=month,

            year=year

        )

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=(
                f"Prediction failed: {str(error)}"
            )

        )


    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    return {

        "project":
            "VIGILORA",

        "prediction_type":
            "aggregate_crime_pattern",

        "input": {

            "crime_type":
                crime_type,

            "area":
                area,

            "hour":
                hour,

            "day_of_week":
                day_of_week,

            "month":
                month,

            "year":
                year
        },

        "predicted_crime_count":
            round(
                float(prediction),
                2
            ),

        "note": (
            "This is an aggregate statistical "
            "estimate based on historical data. "
            "It is not a prediction about an "
            "individual person."
        )
    }
    # ============================================================
# PHASE 10 - MODEL EVALUATION
# ============================================================

@app.get("/model/evaluation")
def get_model_evaluation():

    try:

        result = evaluate_model()

        return {
            "project": "VIGILORA",
            "phase": 10,
            "evaluation": result
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Model evaluation failed: {str(error)}"
        )
        # ============================================================
# PHASE 11 - AI INSIGHTS
# ============================================================

@app.get("/insights")
def get_insights():

    try:

        result = generate_insights()

        return {
            "project": "VIGILORA",
            "phase": 11,
            "data": result
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Insight generation failed: {str(error)}"
        )
        # ============================================================
# ANALYTICS API
# ============================================================

@app.get("/analytics")
def get_analytics(db: Session = Depends(get_db)):

    crimes = db.query(Crime).all()

    total_crimes = len(crimes)

    crime_types = {}

    areas = {}

    for crime in crimes:

        crime_type = crime.crime_type or "Unknown"

        area = crime.area or "Unknown"

        crime_types[crime_type] = (
            crime_types.get(crime_type, 0) + 1
        )

        areas[area] = (
            areas.get(area, 0) + 1
        )

    return {
        "total_crimes": total_crimes,
        "crime_types": crime_types,
        "areas": areas
    }
        
        