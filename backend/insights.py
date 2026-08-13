from pathlib import Path

import pandas as pd


# ============================================================
# PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = (
    BASE_DIR.parent
    / "data"
    / "processed"
    / "crime_cleaned.csv"
)


# ============================================================
# LOAD DATA
# ============================================================

def load_crime_data():

    if not DATA_FILE.exists():

        raise FileNotFoundError(
            f"Crime dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(
        DATA_FILE
    )

    return df


# ============================================================
# GENERATE INSIGHTS
# ============================================================

def generate_insights():

    df = load_crime_data()


    # --------------------------------------------------------
    # Basic validation
    # --------------------------------------------------------

    if df.empty:

        return {
            "status": "no_data",
            "message": "No crime records available."
        }


    total_records = len(df)


    # --------------------------------------------------------
    # MOST COMMON CRIME
    # --------------------------------------------------------

    crime_counts = (
        df["crime_type"]
        .value_counts()
    )

    most_common_crime = (
        crime_counts.index[0]
    )

    most_common_crime_count = int(
        crime_counts.iloc[0]
    )


    # --------------------------------------------------------
    # MOST AFFECTED AREA
    # --------------------------------------------------------

    area_counts = (
        df["area"]
        .value_counts()
    )

    most_common_area = (
        area_counts.index[0]
    )

    most_common_area_count = int(
        area_counts.iloc[0]
    )


    # --------------------------------------------------------
    # DAY ANALYSIS
    # --------------------------------------------------------

    most_common_day = None

    most_common_day_count = 0

    if "day_of_week" in df.columns:

        day_counts = (
            df["day_of_week"]
            .value_counts()
        )

        most_common_day = int(
            day_counts.index[0]
        )

        most_common_day_count = int(
            day_counts.iloc[0]
        )


    # --------------------------------------------------------
    # HOUR ANALYSIS
    # --------------------------------------------------------

    most_common_hour = None

    most_common_hour_count = 0

    if "time" in df.columns:

        parsed_time = pd.to_datetime(
            df["time"],
            errors="coerce"
        )

        hours = (
            parsed_time
            .dt.hour
            .dropna()
        )

        if not hours.empty:

            hour_counts = (
                hours.value_counts()
            )

            most_common_hour = int(
                hour_counts.index[0]
            )

            most_common_hour_count = int(
                hour_counts.iloc[0]
            )


    # --------------------------------------------------------
    # ML DATA STATUS
    # --------------------------------------------------------

    if total_records >= 30:

        ml_status = "sufficient_for_basic_training"

    else:

        ml_status = "insufficient_for_reliable_ml"


    # --------------------------------------------------------
    # HUMAN-READABLE INSIGHTS
    # --------------------------------------------------------

    insights = []


    insights.append(
        f"VIGILORA has analyzed {total_records} "
        f"crime records."
    )


    insights.append(
        f"The most frequently recorded crime type "
        f"is '{most_common_crime}' "
        f"with {most_common_crime_count} record(s)."
    )


    insights.append(
        f"The area with the highest number of "
        f"recorded incidents is '{most_common_area}' "
        f"with {most_common_area_count} record(s)."
    )


    if most_common_day is not None:

        insights.append(
            f"The most frequently observed "
            f"day-of-week index is "
            f"{most_common_day}."
        )


    if most_common_hour is not None:

        insights.append(
            f"The most frequently observed "
            f"hour is approximately "
            f"{most_common_hour:02d}:00."
        )


    if total_records < 30:

        insights.append(
            "The current dataset is too small "
            "for reliable machine-learning "
            "prediction. A larger legitimate "
            "historical dataset is recommended."
        )


    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    return {

        "status": "success",

        "total_records":
            total_records,

        "most_common_crime": {

            "crime_type":
                str(most_common_crime),

            "count":
                most_common_crime_count
        },

        "most_common_area": {

            "area":
                str(most_common_area),

            "count":
                most_common_area_count
        },

        "most_common_day": {

            "day_of_week":
                most_common_day,

            "count":
                most_common_day_count
        },

        "most_common_hour": {

            "hour":
                most_common_hour,

            "count":
                most_common_hour_count
        },

        "ml_status":
            ml_status,

        "insights":
            insights
    }