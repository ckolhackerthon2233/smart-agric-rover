import os
import time
import uuid

import cv2

from ..config import settings
from ..database import SessionLocal
from ..models.sensor import CameraImage
from camera.detect import analyze_frame


class CameraService:
    def __init__(self):
        self.capture = None
        self.output_path = settings.stream_save_path
        os.makedirs(self.output_path, exist_ok=True)

    def start_camera(self):
        if self.capture is None:
            self.capture = cv2.VideoCapture(settings.camera_device_index)
            if not self.capture.isOpened():
                raise RuntimeError("Unable to open camera device")

    def capture_frame(self):
        self.start_camera()
        ret, frame = self.capture.read()
        if not ret:
            raise RuntimeError("Failed to capture frame")
        return frame

    def analyze(self):
        frame = self.capture_frame()
        result = analyze_frame(frame)
        filename = f"frame_{uuid.uuid4().hex}.jpg"
        filepath = os.path.join(self.output_path, filename)
        cv2.imwrite(filepath, result["annotated_frame"])
        self.store_image(filename, result)
        return {
            "filename": filename,
            "labels": result["labels"],
            "metadata": result["metadata"],
        }

    def store_image(self, filename, result):
        session = SessionLocal()
        try:
            image = CameraImage(
                filename=filename,
                label=", ".join(result["labels"]),
                metadata=str(result["metadata"]),
            )
            session.add(image)
            session.commit()
        finally:
            session.close()

    def stream_generator(self):
        self.start_camera()
        while True:
            ret, frame = self.capture.read()
            if not ret:
                break
            _, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


camera_service = CameraService()
