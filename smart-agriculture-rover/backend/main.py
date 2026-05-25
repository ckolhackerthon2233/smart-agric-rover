import logging

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import init_db
from .routes.camera_routes import router as camera_router
from .routes.rover_routes import router as rover_router
from .routes.sensor_routes import router as sensor_router
from .routes.ai_routes import router as ai_router
from .services.serial_service import serial_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend")

app = FastAPI(title="Smart Agriculture Rover API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sensor_router)
app.include_router(rover_router)
app.include_router(camera_router)
app.include_router(ai_router)


@app.on_event("startup")
def startup_event():
    init_db()
    if not serial_manager.is_connected:
        serial_manager.connect()
    logger.info("Smart Agriculture Rover backend started")


@app.get("/api/health")
def health():
    return {"status": "ok", "serial_connected": serial_manager.is_connected}


@app.websocket("/ws/telemetry")
async def telemetry_ws(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await websocket.send_json({
                "latest": serial_manager.latest_data,
                "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
            })
            await websocket.receive_text()
    except WebSocketDisconnect:
        logger.info("Telemetry websocket disconnected")
