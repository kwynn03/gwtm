from sqlalchemy import Column, Integer, String, DateTime, Enum, Float, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geography
from ..database import Base
from server.core.enums.instrumenttype import InstrumentType


class Observatory(Base):
    """A ground-based site that one or more instruments are at, or a network of sites.

    A network has no location; its declination range covers all its sites together.
    """

    __tablename__ = "observatory"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False, unique=True)
    latitude = Column(Float)  # degrees, north positive; null for a network
    longitude = Column(Float)  # degrees, east positive, -180 to 180; null for a network
    elevation = Column(Float)  # metres above sea level
    min_dec = Column(Float, nullable=False, default=-90.0, server_default="-90")
    max_dec = Column(Float, nullable=False, default=90.0, server_default="90")


class Instrument(Base):
    __tablename__ = "instrument"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True)
    instrument_name = Column(String(64))
    nickname = Column(String(25))
    instrument_type = Column(Enum(InstrumentType, name="instrumenttype"))
    datecreated = Column(DateTime)
    submitterid = Column(Integer)
    # Null for space instruments
    observatory_id = Column(
        Integer,
        ForeignKey("public.observatory.id", ondelete="SET NULL"),
        nullable=True,
    )
    observatory = relationship("Observatory", lazy="selectin")


class FootprintCCD(Base):
    __tablename__ = "footprint_ccd"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True)
    instrumentid = Column(Integer)
    footprint = Column(Geography("POLYGON", srid=4326))
