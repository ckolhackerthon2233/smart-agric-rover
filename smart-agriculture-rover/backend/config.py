import os
from pydantic import BaseSettings


class Settings(BaseSettings):
    serial_port: str = os.getenv("SERIAL_PORT", "/dev/ttyUSB0")
    baud_rate: int = int(os.getenv("BAUD_RATE", "115200"))
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./backend/database/agriculture.db")
    moisture_threshold: int = int(os.getenv("MOISTURE_THRESHOLD", "400"))
    alert_phone_number: str = os.getenv("ALERT_PHONE_NUMBER", "+1234567890")
    sms_enabled: bool = os.getenv("SMS_ENABLED", "False").lower() in ("1", "true", "yes")
    camera_device_index: int = int(os.getenv("CAMERA_DEVICE_INDEX", "0"))
    stream_save_path: str = os.getenv("STREAM_SAVE_PATH", "./backend/database/camera_images")

    class Config:
        env_file = ".env"


settings = Settings()
