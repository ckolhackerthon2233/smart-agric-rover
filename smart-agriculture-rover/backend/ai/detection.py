import logging
import numpy as np
import cv2

logger = logging.getLogger("detection_model")
logger.setLevel(logging.INFO)


class PlantDetectionModel:
    """
    YOLO-style detection model for plants, weeds, diseases, and leaves.
    Uses color segmentation and contour analysis as the foundation.
    """

    def __init__(self):
        self.plant_hsv_lower = np.array([25, 40, 40])
        self.plant_hsv_upper = np.array([85, 255, 255])

        self.weed_hsv_lower = np.array([0, 0, 0])
        self.weed_hsv_upper = np.array([180, 255, 50])

        self.disease_hsv_lower = np.array([0, 50, 50])
        self.disease_hsv_upper = np.array([10, 255, 255])

        logger.info("PlantDetectionModel initialized")

    def detect(self, frame, confidence_threshold=0.6):
        """
        Detect plants, weeds, and diseases in a frame.
        Returns a list of detections with bounding boxes and confidence scores.
        """
        if frame is None or frame.size == 0:
            return []

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        h, w = frame.shape[:2]

        detections = []

        # Detect plants (green areas)
        plant_mask = cv2.inRange(hsv, self.plant_hsv_lower, self.plant_hsv_upper)
        plant_detections = self._extract_detections(
            plant_mask, frame, "plant", confidence_threshold
        )
        detections.extend(plant_detections)

        # Detect weeds (dark/brown areas)
        weed_mask = cv2.inRange(hsv, self.weed_hsv_lower, self.weed_hsv_upper)
        weed_detections = self._extract_detections(weed_mask, frame, "weed", confidence_threshold)
        detections.extend(weed_detections)

        # Detect disease/stress (red spots)
        disease_mask = cv2.inRange(hsv, self.disease_hsv_lower, self.disease_hsv_upper)
        disease_detections = self._extract_detections(
            disease_mask, frame, "disease", confidence_threshold
        )
        detections.extend(disease_detections)

        logger.debug(f"Detected {len(detections)} objects in frame")
        return detections

    def _extract_detections(self, mask, frame, label, confidence_threshold):
        """Extract bounding boxes and confidence scores from a mask."""
        detections = []
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 100:  # Ignore very small detections
                continue

            x, y, width, height = cv2.boundingRect(contour)
            confidence = min(1.0, area / 5000)  # Normalize confidence

            if confidence >= confidence_threshold:
                detections.append(
                    {
                        "label": label,
                        "bbox": [x, y, width, height],
                        "confidence": confidence,
                        "area": area,
                    }
                )

        return detections

    def analyze_health_by_color(self, frame):
        """
        Analyze frame and return a health index based on green coverage.
        Green = healthy, red = diseased, brown = dead.
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        h, w = frame.shape[:2]
        total_pixels = h * w

        green_mask = cv2.inRange(hsv, self.plant_hsv_lower, self.plant_hsv_upper)
        red_mask = cv2.inRange(hsv, self.disease_hsv_lower, self.disease_hsv_upper)
        brown_mask = cv2.inRange(hsv, self.weed_hsv_lower, self.weed_hsv_upper)

        green_pct = cv2.countNonZero(green_mask) / total_pixels
        red_pct = cv2.countNonZero(red_mask) / total_pixels
        brown_pct = cv2.countNonZero(brown_mask) / total_pixels

        health_index = (green_pct * 100) - (red_pct * 50) - (brown_pct * 75)
        health_index = max(0, min(100, health_index))

        return {
            "health_index": health_index,
            "green_coverage_pct": green_pct * 100,
            "disease_coverage_pct": red_pct * 100,
            "dead_coverage_pct": brown_pct * 100,
        }

    def get_growth_stage_from_frame(self, frame):
        """
        Estimate growth stage (seedling, vegetative, flowering, fruiting) based on
        frame analysis. This is a simple heuristic; a real model would use CNN features.
        """
        health = self.analyze_health_by_color(frame)
        green_cov = health["green_coverage_pct"]

        if green_cov < 5:
            return "seedling"
        elif green_cov < 20:
            return "early_vegetative"
        elif green_cov < 50:
            return "mid_vegetative"
        elif green_cov < 80:
            return "flowering"
        else:
            return "mature_fruiting"


class FrameAnnotator:
    """Utility to draw detection results on frames."""

    @staticmethod
    def annotate(frame, detections):
        """Draw bounding boxes and labels on frame."""
        annotated = frame.copy()

        for detection in detections:
            x, y, w, h = detection["bbox"]
            label = detection["label"]
            confidence = detection["confidence"]

            color = (0, 255, 0) if label == "plant" else (255, 0, 0) if label == "weed" else (0, 0, 255)
            cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)
            cv2.putText(
                annotated,
                f"{label} {confidence:.2f}",
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1,
            )

        return annotated
