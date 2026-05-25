from fastapi import APIRouter, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse

from ..services.camera_service import camera_service

router = APIRouter(prefix="/api/camera")


@router.get("/latest")
def latest_frame():
    analysis = camera_service.analyze()
    return analysis


@router.get("/stream")
def stream():
    return StreamingResponse(camera_service.stream_generator(), media_type="multipart/x-mixed-replace; boundary=frame")


@router.websocket("/ws/camera")
async def camera_ws(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            frame_info = camera_service.analyze()
            await websocket.send_json(frame_info)
    except WebSocketDisconnect:
        pass
