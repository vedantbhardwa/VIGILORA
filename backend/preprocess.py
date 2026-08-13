from pathlib import Path

import pandas as pd


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

RAW_FILE = (
    BASE_DIR.parent
    / "data"
    / "raw"
    / "crime_data.csv"
)

PROCESSED_DIR = (
    BASE_DIR.parent
    / "data"
    / "processed"
)

PROCESSED_FILE = (
    PROCESSED_DIR
    / "crime_cleaned.csv"
)


# --------------------------------------------------
# REQUIRED COLUMNS
# --------------------------------------------------

REQUIRED_COLUMNS = [
    "crime_type",
    "date",
    "time",
    "latitude",
    "longitude",
    "area"
]


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

def load_data():

    print("📂 Loading raw crime data...")

    if not RAW_FILE.exists():

        raise FileNotFoundError(
            f"Dataset not found: {RAW_FILE}"
        )

    df = pd.read_csv(RAW_FILE)

    print(
        f"✅ Loaded {len(df)} records."
    )

    return df


# --------------------------------------------------
# VALIDATE COLUMNS
# --------------------------------------------------

def validate_columns(df):

    print("🔍 Checking columns...")

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    print("✅ Required columns found.")

    return df


# --------------------------------------------------
# CLEAN TEXT
# --------------------------------------------------

def clean_text(df):

    print("🧹 Cleaning text fields...")

    df["crime_type"] = (
        df["crime_type"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    df["area"] = (
        df["area"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    return df


# --------------------------------------------------
# CLEAN DATE
# --------------------------------------------------

def clean_date(df):

    print("📅 Processing dates...")

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    invalid_dates = df["date"].isna().sum()

    if invalid_dates:

        print(
            f"⚠️ Invalid dates found: {invalid_dates}"
        )

    return df


# --------------------------------------------------
# CLEAN TIME
# --------------------------------------------------

def clean_time(df):

    print("⏰ Processing time...")

    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    ).dt.time

    return df


# --------------------------------------------------
# CLEAN COORDINATES
# --------------------------------------------------

def clean_coordinates(df):

    print("📍 Validating coordinates...")

    df["latitude"] = pd.to_numeric(
        df["latitude"],
        errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"],
        errors="coerce"
    )

    # Valid latitude range
    invalid_latitude = (
        (df["latitude"] < -90)
        | (df["latitude"] > 90)
    )

    # Valid longitude range
    invalid_longitude = (
        (df["longitude"] < -180)
        | (df["longitude"] > 180)
    )

    invalid_coordinates = (
        invalid_latitude
        | invalid_longitude
    )

    count = invalid_coordinates.sum()

    if count:

        print(
            f"⚠️ Invalid coordinates found: {count}"
        )

        df.loc[
            invalid_coordinates,
            ["latitude", "longitude"]
        ] = pd.NA

    else:

        print("✅ Coordinates are valid.")

    return df


# --------------------------------------------------
# REMOVE DUPLICATES
# --------------------------------------------------

def remove_duplicates(df):

    before = len(df)

    df = df.drop_duplicates()

    after = len(df)

    removed = before - after

    print(
        f"🗑️ Removed {removed} duplicate records."
    )

    return df


# --------------------------------------------------
# HANDLE MISSING VALUES
# --------------------------------------------------

def handle_missing_values(df):

    print("🔎 Checking missing values...")

    print(
        df[REQUIRED_COLUMNS]
        .isnull()
        .sum()
    )

    # Crime type is required
    df = df.dropna(
        subset=["crime_type"]
    )

    # Date is required
    df = df.dropna(
        subset=["date"]
    )

    # Area can be unknown
    df["area"] = df["area"].fillna(
        "Unknown"
    )

    return df


# --------------------------------------------------
# FEATURE ENGINEERING
# --------------------------------------------------

def create_features(df):

    print("⚙️ Creating analytical features...")

    df["year"] = df["date"].dt.year

    df["month"] = df["date"].dt.month

    df["day"] = df["date"].dt.day

    df["day_of_week"] = (
        df["date"].dt.day_name()
    )

    df["month_name"] = (
        df["date"].dt.month_name()
    )

    # Crime count helper
    df["crime_count"] = 1

    return df


# --------------------------------------------------
# SAVE DATA
# --------------------------------------------------

def save_data(df):

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        PROCESSED_FILE,
        index=False
    )

    print(
        f"💾 Cleaned dataset saved to:\n"
        f"{PROCESSED_FILE}"
    )


# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------

def main():

    print("\n")
    print("=" * 50)
    print("        VIGILORA DATA PREPROCESSING")
    print("=" * 50)

    df = load_data()

    df = validate_columns(df)

    df = remove_duplicates(df)

    df = clean_text(df)

    df = clean_date(df)

    df = clean_time(df)

    df = clean_coordinates(df)

    df = handle_missing_values(df)

    df = create_features(df)

    save_data(df)

    print("=" * 50)
    print("✅ PREPROCESSING COMPLETE")
    print("=" * 50)

    print(
        f"Final records: {len(df)}"
    )


if __name__ == "__main__":
    main()