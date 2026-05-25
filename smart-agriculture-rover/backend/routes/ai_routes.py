from fastapi import APIRouter, UploadFile, File, Query
from io import BytesIO
import cv2
import numpy as np
from ..services.camera_service import camera_service
from .utils import ai_analyzer

router = APIRouter(prefix="/api/ai")


@router.post("/analyze-frame")
async def analyze_frame(file: UploadFile = File(...), section_id: str = Query(None)):
    """
    Upload a frame for AI analysis.
    Returns detections, health score, growth stage, and annotated frame.
    """
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if frame is None or frame.size == 0:
        return {"error": "Invalid image format"}

    result = ai_analyzer.analyze_camera_frame_full(frame, section_id)
    return {
        "section_id": result["section_id"],
        "detections": result["detections"],
        "health_analysis": result["health_analysis"],
        "estimated_growth_stage": result["estimated_growth_stage"],
        "num_plants_detected": result["num_plants_detected"],
        "num_weeds_detected": result["num_weeds_detected"],
        "num_disease_spots": result["num_disease_spots"],
    }


@router.get("/section/{section_id}/health")
def get_section_health(section_id: str, days_back: int = 7):
    """
    Get health report for a field section.
    Returns health score, risk level, color code, and recommended actions.
    """
    report = ai_analyzer.get_section_health_report(section_id, days_back)
    if not report:
        return {"error": f"No data for section {section_id}"}
    return report


@router.get("/section/{section_id}/forecast")
def forecast_section(
    section_id: str, crop_type: str = "corn", planting_date: str = None, field_area_acres: float = 160.0
):
    """
    Forecast yield and earnings for a section.
    """
    forecast = ai_analyzer.forecast_yield_and_earnings(section_id, crop_type, planting_date, field_area_acres)
    if not forecast:
        return {"error": "Unable to generate forecast"}
    return forecast


@router.get("/section/{section_id}/growth-plan")
def get_growth_plan(section_id: str, crop_type: str = "corn", planting_date: str = None):
    """
    Get a complete growth cycle plan with reminders and stage-specific recommendations.
    """
    plan = ai_analyzer.get_growth_cycle_plan(section_id, crop_type, planting_date)
    return plan


@router.get("/field/ranking")
def rank_field(section_ids: str = Query(...), metric: str = "health_score"):
    """
    Rank multiple field sections by health, yield potential, or earnings.
    section_ids: comma-separated list of section IDs (e.g., "sec1,sec2,sec3")
    """
    sections = [s.strip() for s in section_ids.split(",")]
    rankings = ai_analyzer.rank_sections_by_metric(sections, metric)
    return {"rankings": rankings, "metric": metric}


@router.get("/farm/report")
def get_farm_report(section_ids: str = Query(...)):
    """
    Generate comprehensive farm report.
    section_ids: comma-separated list of section IDs
    """
    sections = [s.strip() for s in section_ids.split(",")]
    report = ai_analyzer.generate_farm_management_report(sections)
    return report


@router.get("/farm/heatmap")
def get_farm_heatmap(section_ids: str = Query(...)):
    """
    Generate a color-coded heatmap of farm health.
    Returns color assignments for each section.
    """
    sections = [s.strip() for s in section_ids.split(",")]
    rankings = ai_analyzer.rank_sections_by_metric(sections, "health_score")

    heatmap = {}
    for rank in rankings:
        section_id = rank["section_id"]
        health_score = rank["health_score"]
        color_code = rank["color_code"]
        heatmap[section_id] = {
            "health_score": health_score,
            "color": color_code,
            "risk_level": rank["risk_level"],
        }

    return {"heatmap": heatmap}


@router.get("/crops/recommendations")
def get_crop_recommendations(crop_type: str = "corn", days_since_planting: int = 30):
    """
    Get recommended actions for a crop at a given growth stage.
    """
    growth_tracker = ai_analyzer.ai.growth_tracker
    growth_stage = growth_tracker.estimate_stage(crop_type, days_since_planting)
    reminders = growth_tracker.get_stage_reminders(crop_type, growth_stage)
    irrigation = growth_tracker.get_irrigation_recommendation(crop_type, growth_stage, 500, 0)
    fertilizer = growth_tracker.get_fertilizer_recommendation(crop_type, growth_stage)

    return {
        "crop_type": crop_type,
        "days_since_planting": days_since_planting,
        "growth_stage": growth_stage,
        "reminders": reminders,
        "irrigation_recommendation": irrigation,
        "fertilizer_recommendation": fertilizer,
    }


@router.get("/health/color-map")
def get_color_map():
    """
    Get the color-code mapping used for farm visualization.
    """
    return {
        "green": {"description": "Best performing section", "health_score_min": 80, "health_score_max": 100},
        "yellow_green": {
            "description": "Healthy but under observation",
            "health_score_min": 60,
            "health_score_max": 79,
        },
        "red": {"description": "Affected section needing action", "health_score_min": 40, "health_score_max": 59},
        "brown": {"description": "Poor or dead section", "health_score_min": 0, "health_score_max": 39},
    }
