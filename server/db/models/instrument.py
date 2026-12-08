from sqlalchemy import Column, Integer, String, DateTime, Enum, Float, ForeignKey
from sqlalchemy.orm import relationship
from geoalchemy2 import Geography
from ..database import Base
from server.core.enums.instrumenttype import InstrumentType


class Observatory(Base):
    """A ground-based observatory site that one or more instruments are at."""

    __tablename__ = "observatory"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False, unique=True)
    latitude = Column(Float, nullable=False)  # degrees, north positive
    longitude = Column(Float, nullable=False)  # degrees, east positive, -180 to 180
    elevation = Column(Float)  # metres above sea level


class Instrument(Base):
    __tablename__ = "instrument"
    __table_args__ = {"schema": "public"}

    id = Column(Integer, primary_key=True)
    instrument_name = Column(String(64))
    nickname = Column(String(25))
    instrument_type = Column(Enum(InstrumentType, name="instrumenttype"))
    datecreated = Column(DateTime)
    submitterid = Column(Integer)
    # Null for space instruments and for networks spread over several sites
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
