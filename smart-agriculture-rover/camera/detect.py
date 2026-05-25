import cv2
import numpy as np


def analyze_frame(frame):
    labels = []
    metadata = {}

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    green_mask = cv2.inRange(hsv, (25, 40, 40), (85, 255, 255))
    red_mask = cv2.inRange(hsv, (0, 50, 50), (10, 255, 255))

    green_area = cv2.countNonZero(green_mask)
    red_area = cv2.countNonZero(red_mask)
    total_area = frame.shape[0] * frame.shape[1]

    if green_area > total_area * 0.05:
        labels.append("plant")
    if red_area > total_area * 0.01:
        labels.append("disease_spot")

    contours, _ = cv2.findContours(green_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    annotated = frame.copy()
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 500:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 2)

    if len(contours) > 0:
        metadata["plant_clusters"] = len(contours)
    metadata["green_coverage_pct"] = round(100.0 * green_area / total_area, 1)
    metadata["red_alert_pct"] = round(100.0 * red_area / total_area, 2)

    if red_area > total_area * 0.02:
        labels.append("disease_warning")
    if green_area < total_area * 0.02:
        labels.append("weed_area")

    if not labels:
        labels.append("no_issue_detected")

    return {
        "annotated_frame": annotated,
        "labels": labels,
        "metadata": metadata,
    }
