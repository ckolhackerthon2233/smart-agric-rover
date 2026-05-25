import logging
from .main import smart_farm_ai
from .detection import PlantDetectionModel, FrameAnnotator
from .prediction import YieldPredictor, EarningsCalculator
from .farm_health import FarmHealthScorer, GrowthStageTracker

logger = logging.getLogger("ai_utils")


class AIAnalyzer:
    """
    Unified interface for all AI operations.
    Use this in FastAPI routes to trigger analysis workflows.
    """

    def __init__(self):
        self.ai = smart_farm_ai
        logger.info("AIAnalyzer initialized")

    def analyze_camera_frame_full(self, frame, section_id: str = None):
        """
        Perform comprehensive frame analysis:
        - Detect plants, weeds, diseases
        - Analyze health by color
        - Estimate growth stage
        """
        detections = self.ai.process_camera_frame(frame)
        health = self.ai.detection_model.analyze_health_by_color(frame)
        growth_stage = self.ai.detection_model.get_growth_stage_from_frame(frame)

        annotated_frame = FrameAnnotator.annotate(frame, detections)

        result = {
            "section_id": section_id,
            "detections": detections,
            "health_analysis": health,
            "estimated_growth_stage": growth_stage,
            "num_plants_detected": sum(1 for d in detections if d["label"] == "plant"),
            "num_weeds_detected": sum(1 for d in detections if d["label"] == "weed"),
            "num_disease_spots": sum(1 for d in detections if d["label"] == "disease"),
            "annotated_frame": annotated_frame,
        }
        logger.info(f"Frame analysis complete for section {section_id}")
        return result

    def get_section_health_report(self, section_id: str, days_back: int = 7):
        """Get a comprehensive health report for a field section."""
        analysis = self.ai.analyze_field_section(section_id, days_back)
        actions = self.ai.health_scorer.get_recommended_actions(
            analysis["health_score"], analysis["risk_level"]
        )
        return {
            **analysis,
            "recommended_actions": actions,
        }

    def forecast_yield_and_earnings(self, section_id: str, crop_type: str, planting_date: str, field_area_acres: float):
        """Forecast yield, earnings, and maturity date for a section."""
        yield_data = self.ai.predict_yield(section_id, crop_type, planting_date)
        if not yield_data:
            return None

        earnings = self.ai.calculate_earnings(
            section_id, crop_type, yield_data["predicted_yield_bushels_per_acre"], field_area_acres
        )

        maturity_date = self.ai.yield_predictor.estimate_maturity_date(crop_type, planting_date)

        return {
            "yield_forecast": yield_data,
            "earnings_forecast": earnings,
            "estimated_maturity": maturity_date,
        }

    def get_growth_cycle_plan(self, section_id: str, crop_type: str, planting_date: str):
        """Get a complete growth cycle plan with reminders and milestones."""
        reminders_data = self.ai.generate_growth_reminders(section_id, crop_type, planting_date)
        growth_stage = reminders_data["growth_stage"]

        # Add stage-specific recommendations
        irrigation_rec = self.ai.growth_tracker.get_irrigation_recommendation(
            crop_type, growth_stage, 500, 0  # Default moisture, no recent rain
        )
        fertilizer_rec = self.ai.growth_tracker.get_fertilizer_recommendation(crop_type, growth_stage)

        return {
            "section_id": section_id,
            "crop_type": crop_type,
            "growth_stage": growth_stage,
            "days_since_planting": reminders_data["days_since_planting"],
            "reminders": reminders_data["reminders"],
            "irrigation_recommendation": irrigation_rec,
            "fertilizer_recommendation": fertilizer_rec,
        }

    def rank_sections_by_metric(self, section_ids: list, metric: str = "health_score"):
        """Rank multiple sections by a specific metric."""
        return self.ai.rank_field_sections(section_ids, metric)

    def generate_farm_management_report(self, section_ids: list):
        """Generate a comprehensive farm report."""
        return self.ai.generate_farm_report(section_ids)


# Singleton instance for use in routes
ai_analyzer = AIAnalyzer()
