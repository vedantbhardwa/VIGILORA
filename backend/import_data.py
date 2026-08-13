from pathlib import Path
from datetime import datetime

import pandas as pd

from database import SessionLocal
from models import Crime


# Project directories
BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = (
    BASE_DIR.parent
    / "data"
    / "raw"
    / "crime_data.csv"
)


def import_crime_data():

    print(f"Reading dataset from: {CSV_PATH}")


    # Check file
    if not CSV_PATH.exists():

        print("❌ Crime dataset not found!")

        return


    # Read CSV
    df = pd.read_csv(CSV_PATH)


    print(f"Found {len(df)} records.")


    db = SessionLocal()


    try:

        for _, row in df.iterrows():

            crime = Crime(

                crime_type=row["crime_type"],

                date=datetime.strptime(
                    row["date"],
                    "%Y-%m-%d"
                ).date(),

                time=datetime.strptime(
                    row["time"],
                    "%H:%M"
                ).time(),

                latitude=float(
                    row["latitude"]
                ),

                longitude=float(
                    row["longitude"]
                ),

                area=row["area"]
            )


            db.add(crime)


        db.commit()


        print(
            f"✅ Imported {len(df)} crime records."
        )


    except Exception as error:

        db.rollback()

        print("❌ Import failed:")

        print(error)


    finally:

        db.close()


if __name__ == "__main__":

    import_crime_data()