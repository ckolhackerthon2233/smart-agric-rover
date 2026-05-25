import logging

from ..config import settings

logger = logging.getLogger("sms_service")
logger.setLevel(logging.INFO)


def send_sms(message: str, phone_number: str = None) -> bool:
    from .serial_service import serial_manager

    phone_number = phone_number or settings.alert_phone_number
    if not phone_number:
        logger.error("No alert phone number configured.")
        return False

    payload = f"sms:{phone_number}:{message}"
    success = serial_manager.write_command(payload)
    if success:
        logger.info(f"Queued SMS alert to {phone_number}")
    else:
        logger.error("Failed to queue SMS alert.")
    return success
