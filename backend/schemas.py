from datetime import date, time as datetime_time

from pydantic import BaseModel


class CrimeResponse(BaseModel):

    id: int

    crime_type: str

    date: date

    time: datetime_time | None = None

    latitude: float | None = None

    longitude: float | None = None

    area: str | None = None

    class Config:
        from_attributes = True