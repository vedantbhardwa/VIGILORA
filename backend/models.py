from sqlalchemy import Column, Integer, String, Date, Time, Float

from database import Base


class Crime(Base):
    __tablename__ = "crimes"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    crime_type = Column(
        String(100),
        nullable=False
    )

    date = Column(
        Date,
        nullable=False
    )

    time = Column(
        Time,
        nullable=True
    )

    latitude = Column(
        Float,
        nullable=True
    )

    longitude = Column(
        Float,
        nullable=True
    )

    area = Column(
        String(100),
        nullable=True
    )