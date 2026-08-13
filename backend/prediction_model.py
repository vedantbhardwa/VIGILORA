from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR.parent
    / "data"
    / "processed"
    / "crime_cleaned.csv"
)

OUTPUT_DIR = (
    BASE_DIR.parent
    / "data"
    / "processed"
)

MODEL_FILE = (
    OUTPUT_DIR
    / "crime_prediction_model.joblib"
)

METRICS_FILE = (
    OUTPUT_DIR
    / "prediction_metrics.json"
)


# ============================================================
# LOAD DATA
# ============================================================

def load_data():

    print("📂 Loading crime dataset...")

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Dataset not found:\n{INPUT_FILE}"
        )

    df = pd.read_csv(
        INPUT_FILE
    )

    print(
        f"✅ Loaded {len(df)} records."
    )

    return df


# ============================================================
# PREPARE DATA
# ============================================================

def prepare_data(df):

    required_columns = [
        "crime_type",
        "area",
        "date",
        "time"
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:

        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing)
        )

    # ----------------------------------------------
    # DATE
    # ----------------------------------------------

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    # ----------------------------------------------
    # TIME
    # ----------------------------------------------

    parsed_time = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    df["hour"] = (
        parsed_time.dt.hour
    )

    # ----------------------------------------------
    # REMOVE INVALID DATA
    # ----------------------------------------------

    df = df.dropna(
        subset=[
            "date",
            "hour",
            "crime_type",
            "area"
        ]
    ).copy()

    # ----------------------------------------------
    # TIME FEATURES
    # ----------------------------------------------

    df["hour"] = (
        df["hour"]
        .astype(int)
    )

    df["day_of_week"] = (
        df["date"]
        .dt.dayofweek
    )

    df["month"] = (
        df["date"]
        .dt.month
    )

    df["year"] = (
        df["date"]
        .dt.year
    )

    return df


# ============================================================
# CREATE TRAINING DATA
# ============================================================

def create_training_data(df):
    
    """
    Create aggregate crime-pattern data.

    We use broader features instead of grouping by
    every individual year/month combination.
    """

    grouped = (
        df.groupby(
            [
                "crime_type",
                "area",
                "hour",
                "day_of_week"
            ]
        )
        .size()
        .reset_index(
            name="crime_count"
        )
    )

    return grouped


# ============================================================
# TRAIN MODEL
# ============================================================

def train_model(data):

    features = [
    "crime_type",
    "area",
    "hour",
    "day_of_week"
]

    target = "crime_count"

    X = data[features]

    y = data[target]


    # ----------------------------------------------
    # DATASET CHECK
    # ----------------------------------------------

    if len(data) < 30:

        raise ValueError(
            f"""
Not enough aggregated records for ML training.

Current training records: {len(data)}

Minimum recommended: 30

Please use a larger legitimate historical
crime dataset.

Do NOT generate fake crime records.
"""
        )


    # ----------------------------------------------
    # TRAIN / TEST SPLIT
    # ----------------------------------------------

    X_train, X_test, y_train, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42
        )
    )


    # ----------------------------------------------
    # FEATURES
    # ----------------------------------------------

    categorical_features = [
        "crime_type",
        "area"
    ]

    numerical_features = [
    "hour",
    "day_of_week"
]


    preprocessor = ColumnTransformer(
        transformers=[

            (
                "categorical",

                OneHotEncoder(
                    handle_unknown="ignore"
                ),

                categorical_features
            ),

            (
                "numerical",

                "passthrough",

                numerical_features
            )
        ]
    )


    # ----------------------------------------------
    # RANDOM FOREST
    # ----------------------------------------------

    model = RandomForestRegressor(

        n_estimators=200,

        random_state=42,

        n_jobs=-1
    )


    pipeline = Pipeline(
        steps=[

            (
                "preprocessor",
                preprocessor
            ),

            (
                "model",
                model
            )
        ]
    )


    print(
        "🤖 Training Random Forest..."
    )


    pipeline.fit(
        X_train,
        y_train
    )


    # ----------------------------------------------
    # EVALUATION
    # ----------------------------------------------

    predictions = pipeline.predict(
        X_test
    )


    mae = mean_absolute_error(
        y_test,
        predictions
    )


    print(
        f"📊 Mean Absolute Error: {mae:.3f}"
    )


    return pipeline, mae


# ============================================================
# SAVE MODEL
# ============================================================

def save_model(
    pipeline,
    mae
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    joblib.dump(
        pipeline,
        MODEL_FILE
    )


    metrics = {

        "model":
            "RandomForestRegressor",

        "mean_absolute_error":
            float(mae)

    }


    with open(
        METRICS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metrics,
            file,
            indent=4
        )


    print(
        "💾 Model saved:"
    )

    print(
        MODEL_FILE
    )


# ============================================================
# LOAD TRAINED MODEL
# ============================================================

def load_model():

    if not MODEL_FILE.exists():

        raise FileNotFoundError(
            f"""
Prediction model not found:

{MODEL_FILE}

Run:

python prediction_model.py

to train the model first.
"""
        )

    model = joblib.load(
        MODEL_FILE
    )

    print(
        "✅ Prediction model loaded."
    )

    return model


# ============================================================
# PREDICT CRIME
# ============================================================

def predict_crime(

    model,

    crime_type: str,

    area: str,

    hour: int,

    day_of_week: int,

    month: int,

    year: int

):

    # ----------------------------------------------
    # INPUT DATA
    # ----------------------------------------------

    data = pd.DataFrame(
        [
            {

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
            }
        ]
    )


    # ----------------------------------------------
    # MODEL PREDICTION
    # ----------------------------------------------

    prediction = model.predict(
        data
    )[0]


    # ----------------------------------------------
    # PREVENT NEGATIVE VALUE
    # ----------------------------------------------

    prediction = max(
        0,
        float(prediction)
    )


    return prediction


# ============================================================
# TRAINING MAIN
# ============================================================

def main():

    print()

    print(
        "=" * 60
    )

    print(
        "       VIGILORA AI PREDICTION MODEL"
    )

    print(
        "=" * 60
    )


    # Load dataset

    df = load_data()


    # Prepare dataset

    df = prepare_data(
        df
    )


    print(
        f"📊 Valid records: {len(df)}"
    )


    # Create training data

    training_data = (
        create_training_data(
            df
        )
    )


    print(
        f"📊 Aggregated training rows: "
        f"{len(training_data)}"
    )


    # Train

    pipeline, mae = train_model(
        training_data
    )


    # Save

    save_model(
        pipeline,
        mae
    )


    print()

    print(
        "=" * 60
    )

    print(
        "✅ PHASE 9 MODEL TRAINING COMPLETE"
    )

    print(
        "=" * 60
    )


# ============================================================
# RUN TRAINING
# ============================================================

if __name__ == "__main__":

    main()