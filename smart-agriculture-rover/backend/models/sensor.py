from datetime import datetime
from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from ..database import Base


class SensorData(Base):
    __tablename__ = "sensor_data"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    distance = Column(Float, nullable=False)
    soil_moisture = Column(Float, nullable=False)
    left_sensor = Column(Float, nullable=False)
    right_sensor = Column(Float, nullable=False)
    obstacle_status = Column(String(64), nullable=False)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    level = Column(String(32), nullable=False)
    code = Column(String(64), nullable=True)
    message = Column(Text, nullable=False)


class CameraImage(Base):
    __tablename__ = "camera_images"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    filename = Column(String(256), nullable=False)
    label = Column(String(128), nullable=True)
    metadata = Column(Text, nullable=True)
