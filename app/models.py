from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    latitude = Column(Float)
    longitude = Column(Float)

    telemetry_logs = relationship("TelemetryLog", back_populates="location", cascade="all, delete-orphan")
    interactions = relationship("Interaction", back_populates="location", cascade="all, delete-orphan")


class TelemetryLog(Base):
    __tablename__ = "telemetry_logs"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    soil_moisture = Column(Float)
    temperature = Column(Float)

    location = relationship("Location", back_populates="telemetry_logs")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"))
    action_taken = Column(String)
    green_points_earned = Column(Integer)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    location = relationship("Location", back_populates="interactions")
