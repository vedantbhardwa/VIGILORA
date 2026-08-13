from pathlib import Path
import json

import numpy as np
import pandas as pd

from sklearn.cluster import DBSCAN


# --------------------------------------------------
# PATHS
# --------------------------------------------------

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

OUTPUT_FILE = OUTPUT_DIR / "hotspots.json"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

def load_data():

    print("📂 Loading cleaned crime data...")

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    print(f"✅ Loaded {len(df)} records.")

    return df


# --------------------------------------------------
# VALIDATE LOCATION DATA
# --------------------------------------------------

def prepare_coordinates(df):

    print("📍 Preparing coordinates...")

    df["latitude"] = pd.to_numeric(
        df["latitude"],
        errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "latitude",
            "longitude"
        ]
    ).copy()

    if len(df) < 2:

        raise ValueError(
            "Not enough valid geographic records "
            "for clustering."
        )

    return df


# --------------------------------------------------
# HOTSPOT DETECTION
# --------------------------------------------------

def detect_hotspots(df):

    print("🤖 Running DBSCAN clustering...")

    coordinates = df[
        ["latitude", "longitude"]
    ].to_numpy()

    # Small demonstration dataset.
    # For production geographic analysis,
    # this parameter should be calibrated
    # to the geographic scale of the dataset.
    model = DBSCAN(
        eps=0.01,
        min_samples=2
    )

    labels = model.fit_predict(
        coordinates
    )

    df["cluster"] = labels

    return df


# --------------------------------------------------
# BUILD HOTSPOT RESULTS
# --------------------------------------------------

def build_hotspot_results(df):

    hotspots = []

    clusters = sorted(
        cluster
        for cluster in df["cluster"].unique()
        if cluster != -1
    )

    for cluster_id in clusters:

        cluster_data = df[
            df["cluster"] == cluster_id
        ]

        crime_count = len(
            cluster_data
        )

        latitude = float(
            cluster_data["latitude"].mean()
        )

        longitude = float(
            cluster_data["longitude"].mean()
        )

        crime_types = (
            cluster_data["crime_type"]
            .value_counts()
            .to_dict()
        )

        areas = (
            cluster_data["area"]
            .value_counts()
            .to_dict()
        )

        hotspots.append({

            "hotspot_id": int(
                cluster_id
            ),

            "latitude": latitude,

            "longitude": longitude,

            "crime_count": int(
                crime_count
            ),

            "crime_types": {
                str(key): int(value)
                for key, value
                in crime_types.items()
            },

            "areas": {
                str(key): int(value)
                for key, value
                in areas.items()
            }
        })

    return hotspots


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

def save_results(hotspots):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    result = {
        "total_hotspots": len(hotspots),
        "hotspots": hotspots
    }

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=4
        )

    print(
        f"💾 Saved hotspot data to:\n"
        f"{OUTPUT_FILE}"
    )


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print()
    print("=" * 55)
    print("        VIGILORA AI HOTSPOT DETECTION")
    print("=" * 55)

    df = load_data()

    df = prepare_coordinates(df)

    df = detect_hotspots(df)

    hotspots = build_hotspot_results(df)

    save_results(hotspots)

    print()
    print(
        f"🔥 Hotspots detected: "
        f"{len(hotspots)}"
    )

    print("=" * 55)
    print("✅ PHASE 6 COMPLETE")
    print("=" * 55)


if __name__ == "__main__":
    main()