import json
import logging
import threading
import time

import serial

from ..config import settings
from ..database import SessionLocal
from ..models.sensor import SensorData, Alert
from .sms_service import send_sms

logger = logging.getLogger("serial_service")
logger.setLevel(logging.INFO)


class SerialManager:
    def __init__(self, port: str, baud_rate: int):
        self.port = port
        self.baud_rate = baud_rate
        self.connection = None
        self.running = False
        self.latest_data = None
        self.thread = None

    def connect(self):
        try:
            self.connection = serial.Serial(self.port, self.baud_rate, timeout=1)
            self.running = True
            logger.info(f"Connected to serial port {self.port} at {self.baud_rate}")
        except Exception as exc:
            logger.warning(f"Unable to connect to serial port {self.port}: {exc}")
            self.connection = None
            self.running = False

    @property
    def is_connected(self) -> bool:
        return self.connection is not None and self.connection.is_open

    def write_command(self, command: str) -> bool:
        if not self.is_connected:
            logger.warning("Serial not connected. Attempting reconnect.")
            self.connect()

        if self.is_connected:
            payload = command.strip() + "\n"
            self.connection.write(payload.encode("utf-8"))
            logger.info(f"Sent command: {command}")
            return True

        logger.error("Failed to send serial command. No active connection.")
        return False

    def read_loop(self):
        if not self.is_connected:
            self.connect()

        while self.running:
            try:
                raw = self.connection.readline().decode("utf-8", errors="ignore").strip()
                if not raw:
                    time.sleep(0.1)
                    continue

                logger.debug(f"Serial read: {raw}")
                data = self.parse_sensor_payload(raw)
                if data is not None:
                    self.latest_data = data
                    self.persist_sensor_data(data)
                    self.check_alerts(data)
            except Exception as exc:
                logger.error(f"Serial read error: {exc}")
                time.sleep(1)

    def parse_sensor_payload(self, raw: str):
        try:
            parts = dict(item.split(":") for item in raw.split(",") if ":" in item)
            return {
                "distance": float(parts.get("distance", "0")),
                "soil_moisture": float(parts.get("soil", "0")),
                "left_sensor": float(parts.get("left", "0")),
                "right_sensor": float(parts.get("right", "0")),
                "obstacle_status": parts.get("obstacle", "unknown"),
                "raw": raw,
            }
        except Exception:
            logger.warning("Malformed payload received from Arduino: %s", raw)
            return None

    def persist_sensor_data(self, data):
        session = SessionLocal()
        try:
            sensor = SensorData(
                distance=data["distance"],
                soil_moisture=data["soil_moisture"],
                left_sensor=data["left_sensor"],
                right_sensor=data["right_sensor"],
                obstacle_status=data["obstacle_status"],
            )
            session.add(sensor)
            session.commit()
        finally:
            session.close()

    def check_alerts(self, data):
        if data["soil_moisture"] < settings.moisture_threshold:
            self.store_alert(
                level="warning",
                code="soil_low",
                message=f"Soil moisture below threshold: {data['soil_moisture']}",
            )
            if settings.sms_enabled:
                send_sms("Warning: Soil moisture low in field section.")

    def store_alert(self, level: str, code: str, message: str):
        session = SessionLocal()
        try:
            alert = Alert(level=level, code=code, message=message)
            session.add(alert)
            session.commit()
        finally:
            session.close()

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.thread = threading.Thread(target=self.read_loop, daemon=True)
        self.running = True
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)


serial_manager = SerialManager(settings.serial_port, settings.baud_rate)
serial_manager.start()
