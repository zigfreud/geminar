from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, PrimaryKeyConstraint, String
from sqlalchemy.orm import relationship

from app.database import Base


class Location(Base):
    __tablename__ = "Locations"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    telemetry_logs = relationship("TelemetryLog", back_populates="location", cascade="all, delete-orphan")
    interactions = relationship("Interaction", back_populates="location", cascade="all, delete-orphan")


class TelemetryLog(Base):
    __tablename__ = "Telemetry_Logs"

    timestamp = Column(DateTime, nullable=False)
    location_id = Column(Integer, ForeignKey("Locations.id"), nullable=False)
    umidade = Column(Float, nullable=False)
    temperatura = Column(Float, nullable=False)

    __table_args__ = (
        PrimaryKeyConstraint("timestamp", "location_id", name="pk_telemetry_logs"),
    )

    location = relationship("Location", back_populates="telemetry_logs")


class Interaction(Base):
    __tablename__ = "Interactions"

    user_id = Column(String, nullable=False)
    location_id = Column(Integer, ForeignKey("Locations.id"), nullable=False)
    action_taken = Column(String, nullable=False)
    green_points = Column(Integer, nullable=False, default=0)

    __table_args__ = (
        PrimaryKeyConstraint("user_id", "location_id", "action_taken", name="pk_interactions"),
    )

    location = relationship("Location", back_populates="interactions")
