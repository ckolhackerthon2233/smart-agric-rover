from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..models.sensor import SensorData, Alert

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def serialize_sensor(sensor: SensorData):
    return {
        "id": sensor.id,
        "timestamp": sensor.timestamp.isoformat() if sensor.timestamp else None,
        "distance": sensor.distance,
        "soil_moisture": sensor.soil_moisture,
        "left_sensor": sensor.left_sensor,
        "right_sensor": sensor.right_sensor,
        "obstacle_status": sensor.obstacle_status,
    }


def serialize_alert(alert: Alert):
    return {
        "id": alert.id,
        "timestamp": alert.timestamp.isoformat() if alert.timestamp else None,
        "level": alert.level,
        "code": alert.code,
        "message": alert.message,
    }


@router.get("/api/sensors")
def get_sensors(limit: int = 50, db: Session = Depends(get_db)):
    sensors = db.query(SensorData).order_by(SensorData.timestamp.desc()).limit(limit).all()
    return [serialize_sensor(sensor) for sensor in sensors]


@router.get("/api/latest")
def get_latest(db: Session = Depends(get_db)):
    latest = db.query(SensorData).order_by(SensorData.timestamp.desc()).first()
    if not latest:
        raise HTTPException(status_code=404, detail="No sensor data available")
    return serialize_sensor(latest)


@router.get("/api/history")
def get_history(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    sensors = db.query(SensorData).order_by(SensorData.timestamp.desc()).offset(skip).limit(limit).all()
    return [serialize_sensor(sensor) for sensor in sensors]


@router.get("/api/alerts")
def get_alerts(limit: int = 50, db: Session = Depends(get_db)):
    alerts = db.query(Alert).order_by(Alert.timestamp.desc()).limit(limit).all()
    return [serialize_alert(alert) for alert in alerts]
