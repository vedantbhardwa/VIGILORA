from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_FILE = (
    BASE_DIR.parent
    / "data"
    / "processed"
    / "crime_prediction_model.joblib"
)

DATA_FILE = (
    BASE_DIR.parent
    / "data"
    / "processed"
    / "crime_cleaned.csv"
)

OUTPUT_FILE = (
    BASE_DIR.parent
    / "data"
    / "processed"
    / "model_evaluation.json"
)


# ============================================================
# CHECK MODEL
# ============================================================

def check_model():

    if not MODEL_FILE.exists():

        return False

    return True


# ============================================================
# LOAD DATA
# ============================================================

def load_data():

    if not DATA_FILE.exists():

        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(
        DATA_FILE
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
            "Missing columns: "
            + ", ".join(missing)
        )


    # Date

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )


    # Time

    parsed_time = pd.to_datetime(
        df["time"],
        errors="coerce"
    )


    df["hour"] = (
        parsed_time.dt.hour
    )


    df["day_of_week"] = (
        df["date"].dt.dayofweek
    )


    df = df.dropna(
        subset=[
            "crime_type",
            "area",
            "hour",
            "day_of_week"
        ]
    ).copy()


    # --------------------------------------------------------
    # Same aggregation used by Phase 9
    # --------------------------------------------------------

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
# EVALUATE MODEL
# ============================================================

def evaluate_model():

    print(
        "🔎 Starting VIGILORA model evaluation..."
    )


    # --------------------------------------------------------
    # Model check
    # --------------------------------------------------------

    if not check_model():

        print(
            "⚠️ ML model does not exist."
        )

        print(
            "Evaluation will be unavailable "
            "until Phase 9 successfully trains "
            "a model."
        )

        return {
            "status": "not_available",

            "reason":
                "ML model not trained",

            "model_file":
                str(MODEL_FILE)
        }


    # --------------------------------------------------------
    # Load
    # --------------------------------------------------------

    model = joblib.load(
        MODEL_FILE
    )

    df = load_data()

    data = prepare_data(
        df
    )


    # --------------------------------------------------------
    # Check sample size
    # --------------------------------------------------------

    if len(data) < 30:

        return {

            "status":
                "insufficient_data",

            "training_records":
                len(data),

            "recommended_minimum":
                30,

            "message":
                (
                    "Not enough historical "
                    "observations for reliable "
                    "model evaluation."
                )
        }


    # --------------------------------------------------------
    # Features
    # --------------------------------------------------------

    features = [
        "crime_type",
        "area",
        "hour",
        "day_of_week"
    ]


    X = data[features]

    y = data["crime_count"]


    # --------------------------------------------------------
    # Predictions
    # --------------------------------------------------------

    predictions = model.predict(
        X
    )


    # --------------------------------------------------------
    # Metrics
    # --------------------------------------------------------

    mae = mean_absolute_error(
        y,
        predictions
    )


    rmse = mean_squared_error(
        y,
        predictions
    ) ** 0.5


    r2 = r2_score(
        y,
        predictions
    )


    # --------------------------------------------------------
    # Results
    # --------------------------------------------------------

    results = {

        "status":
            "evaluated",

        "model":
            "RandomForestRegressor",

        "records":
            len(data),

        "MAE":
            round(
                float(mae),
                4
            ),

        "RMSE":
            round(
                float(rmse),
                4
            ),

        "R2":
            round(
                float(r2),
                4
            )
    }


    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4
        )


    print(
        "✅ Evaluation completed."
    )

    print(
        f"MAE  : {mae:.4f}"
    )

    print(
        f"RMSE : {rmse:.4f}"
    )

    print(
        f"R²   : {r2:.4f}"
    )


    return results


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 60)

    print(
        "       VIGILORA PHASE 10"
    )

    print(
        "       MODEL EVALUATION"
    )

    print("=" * 60)


    result = evaluate_model()


    print()
    print(result)