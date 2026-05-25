from fastapi import APIRouter

from ..services.rover_service import rover_service

router = APIRouter(prefix="/api/rover")


@router.post("/forward")
def forward():
    return {"success": rover_service.send_command("forward")}


@router.post("/back")
def back():
    return {"success": rover_service.send_command("backward")}


@router.post("/left")
def left():
    return {"success": rover_service.send_command("left")}


@router.post("/right")
def right():
    return {"success": rover_service.send_command("right")}


@router.post("/stop")
def stop():
    return {"success": rover_service.stop()}
