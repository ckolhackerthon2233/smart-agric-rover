from .serial_service import serial_manager


class RoverService:
    def send_command(self, direction: str) -> bool:
        command = f"move:{direction}"
        return serial_manager.write_command(command)

    def stop(self) -> bool:
        return serial_manager.write_command("move:stop")


rover_service = RoverService()
