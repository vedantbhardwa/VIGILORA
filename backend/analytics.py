from pathlib import Path
import json

import pandas as pd


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

PROCESSED_FILE = (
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

OUTPUT_FILE = OUTPUT_DIR / "analytics.json"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

def load_data():

    print("📂 Loading cleaned crime data...")

    if not PROCESSED_FILE.exists():

        raise FileNotFoundError(
            f"Cleaned dataset not found: {PROCESSED_FILE}"
        )

    df = pd.read_csv(PROCESSED_FILE)

    print(f"✅ Loaded {len(df)} records.")

    return df


# --------------------------------------------------
# BASIC STATISTICS
# --------------------------------------------------

def basic_statistics(df):

    total_crimes = len(df)

    total_crime_types = (
        df["crime_type"]
        .nunique()
    )

    total_areas = (
        df["area"]
        .nunique()
    )

    return {
        "total_crimes": int(total_crimes),
        "total_crime_types": int(total_crime_types),
        "total_areas": int(total_areas)
    }


# --------------------------------------------------
# CRIME TYPE ANALYSIS
# --------------------------------------------------

def crime_type_analysis(df):

    result = (
        df["crime_type"]
        .value_counts()
        .to_dict()
    )

    return {
        str(key): int(value)
        for key, value in result.items()
    }


# --------------------------------------------------
# AREA ANALYSIS
# --------------------------------------------------

def area_analysis(df):

    result = (
        df["area"]
        .value_counts()
        .to_dict()
    )

    return {
        str(key): int(value)
        for key, value in result.items()
    }


# --------------------------------------------------
# MONTHLY TREND
# --------------------------------------------------

def monthly_trend(df):

    result = (
        df.groupby(
            ["year", "month"]
        )
        .size()
        .reset_index(
            name="crime_count"
        )
    )

    return result.to_dict(
        orient="records"
    )


# --------------------------------------------------
# DAY OF WEEK ANALYSIS
# --------------------------------------------------

def weekday_analysis(df):

    result = (
        df["day_of_week"]
        .value_counts()
        .to_dict()
    )

    return {
        str(key): int(value)
        for key, value in result.items()
    }


# --------------------------------------------------
# PEAK CRIME TIME
# --------------------------------------------------

def peak_time_analysis(df):

    if "time" not in df.columns:

        return {
            "peak_hour": None
        }

    time_values = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    hours = time_values.dt.hour

    hour_counts = (
        hours
        .value_counts()
    )

    if hour_counts.empty:

        return {
            "peak_hour": None
        }

    peak_hour = int(
        hour_counts.idxmax()
    )

    return {
        "peak_hour": peak_hour,
        "peak_hour_label": (
            f"{peak_hour:02d}:00"
        )
    }


# --------------------------------------------------
# LOCATION ANALYSIS
# --------------------------------------------------

def location_analysis(df):

    location_df = (
        df.groupby(
            ["area", "latitude", "longitude"]
        )
        .size()
        .reset_index(
            name="crime_count"
        )
    )

    return location_df.to_dict(
        orient="records"
    )


# --------------------------------------------------
# TOP CRIME
# --------------------------------------------------

def top_crime(df):

    counts = (
        df["crime_type"]
        .value_counts()
    )

    if counts.empty:

        return None

    return str(
        counts.idxmax()
    )


# --------------------------------------------------
# TOP AREA
# --------------------------------------------------

def top_area(df):

    counts = (
        df["area"]
        .value_counts()
    )

    if counts.empty:

        return None

    return str(
        counts.idxmax()
    )


# --------------------------------------------------
# GENERATE ANALYTICS
# --------------------------------------------------

def generate_analytics(df):

    analytics = {

        "summary": basic_statistics(df),

        "crime_types": crime_type_analysis(df),

        "areas": area_analysis(df),

        "monthly_trend": monthly_trend(df),

        "weekday_analysis": weekday_analysis(df),

        "peak_time": peak_time_analysis(df),

        "locations": location_analysis(df),

        "top_crime": top_crime(df),

        "top_area": top_area(df)
    }

    return analytics


# --------------------------------------------------
# SAVE ANALYTICS
# --------------------------------------------------

def save_analytics(data):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4
        )

    print(
        f"💾 Analytics saved to:\n{OUTPUT_FILE}"
    )


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print()
    print("=" * 55)
    print("          VIGILORA CRIME ANALYTICS")
    print("=" * 55)

    df = load_data()

    analytics = generate_analytics(df)

    save_analytics(analytics)

    print()
    print("📊 ANALYTICS SUMMARY")
    print("-" * 30)

    print(
        f"Total crimes: "
        f"{analytics['summary']['total_crimes']}"
    )

    print(
        f"Crime types: "
        f"{analytics['summary']['total_crime_types']}"
    )

    print(
        f"Areas: "
        f"{analytics['summary']['total_areas']}"
    )

    print(
        f"Top crime: "
        f"{analytics['top_crime']}"
    )

    print(
        f"Top area: "
        f"{analytics['top_area']}"
    )

    print(
        f"Peak hour: "
        f"{analytics['peak_time']['peak_hour_label']}"
    )

    print()
    print("=" * 55)
    print("✅ PHASE 4 ANALYTICS COMPLETE")
    print("=" * 55)


if __name__ == "__main__":
    main()