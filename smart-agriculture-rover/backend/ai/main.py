import logging
from datetime import datetime, timedelta

from ..database import SessionLocal
from ..models.sensor import SensorData, Alert
from .detection import PlantDetectionModel
from .prediction import YieldPredictor, EarningsCalculator
from .farm_health import FarmHealthScorer, GrowthStageTracker

logger = logging.getLogger("ai_main")
logger.setLevel(logging.INFO)


class SmartFarmAI:
    """Main orchestrator for all AI and farm intelligence operations."""

    def __init__(self):
        self.detection_model = PlantDetectionModel()
        self.yield_predictor = YieldPredictor()
        self.earnings_calc = EarningsCalculator()
        self.health_scorer = FarmHealthScorer()
        self.growth_tracker = GrowthStageTracker()
        logger.info("SmartFarmAI initialized")

    def process_camera_frame(self, frame, confidence_threshold=0.6):
        """
        Analyze a camera frame for plants, weeds, diseases, and growth stage.
        Returns detection results with bounding boxes and confidence scores.
        """
        detections = self.detection_model.detect(frame, confidence_threshold)
        logger.debug(f"Frame analysis complete. Detections: {len(detections)}")
        return detections

    def analyze_field_section(self, section_id: str, days_back: int = 7):
        """
        Analyze a specific field section using historical sensor and camera data.
        Returns health score, risk level, and recommended actions.
        """
        session = SessionLocal()
        try:
            # Fetch historical sensor data for the section
            cutoff_date = datetime.utcnow() - timedelta(days=days_back)
            sensor_history = (
                session.query(SensorData)
                .filter(SensorData.timestamp >= cutoff_date)
                .order_by(SensorData.timestamp)
                .all()
            )

            if not sensor_history:
                logger.warning(f"No sensor data found for section {section_id}")
                return None

            # Score the field section
            health_data = {
                "soil_moisture_avg": sum(s.soil_moisture for s in sensor_history) / len(sensor_history),
                "soil_moisture_min": min(s.soil_moisture for s in sensor_history),
                "soil_moisture_max": max(s.soil_moisture for s in sensor_history),
                "distance_avg": sum(s.distance for s in sensor_history) / len(sensor_history),
                "obstacle_events": sum(1 for s in sensor_history if s.obstacle_status == "blocked"),
                "total_readings": len(sensor_history),
            }

            health_score = self.health_scorer.calculate_health_score(health_data)
            risk_level = self.health_scorer.classify_risk_level(health_score)
            color_code = self.health_scorer.map_health_to_color(health_score)

            logger.info(f"Section {section_id}: health={health_score:.2f}, risk={risk_level}, color={color_code}")
            return {
                "section_id": section_id,
                "health_score": health_score,
                "risk_level": risk_level,
                "color_code": color_code,
                "metrics": health_data,
            }
        finally:
            session.close()

    def predict_yield(self, section_id: str, crop_type: str = "corn", planting_date: str = None):
        """
        Predict crop yield for a field section based on historical sensor trends
        and growth stage analysis.
        """
        session = SessionLocal()
        try:
            if not planting_date:
                planting_date = datetime.utcnow() - timedelta(days=60)  # Assume 60 days into growth
            else:
                planting_date = datetime.fromisoformat(planting_date)

            # Fetch all sensor data since planting
            sensor_history = (
                session.query(SensorData)
                .filter(SensorData.timestamp >= planting_date)
                .order_by(SensorData.timestamp)
                .all()
            )

            if not sensor_history:
                logger.warning(f"No sensor history for yield prediction on {section_id}")
                return None

            # Calculate growth stage
            days_since_planting = (datetime.utcnow() - planting_date).days
            growth_stage = self.growth_tracker.estimate_stage(crop_type, days_since_planting)

            # Extract time-series features
            moisture_trend = self.yield_predictor.calculate_trend(
                [s.soil_moisture for s in sensor_history]
            )
            health_score = self.health_scorer.calculate_health_score(
                {
                    "soil_moisture_avg": sum(s.soil_moisture for s in sensor_history) / len(sensor_history),
                    "distance_avg": sum(s.distance for s in sensor_history) / len(sensor_history),
                    "obstacle_events": sum(1 for s in sensor_history if s.obstacle_status == "blocked"),
                }
            )

            # Predict yield
            yield_estimate = self.yield_predictor.predict(
                crop_type, growth_stage, moisture_trend, health_score, days_since_planting
            )

            logger.info(f"Yield prediction for {section_id}: {yield_estimate} bushels/acre")
            return {
                "section_id": section_id,
                "crop_type": crop_type,
                "days_since_planting": days_since_planting,
                "growth_stage": growth_stage,
                "predicted_yield_bushels_per_acre": yield_estimate,
                "moisture_trend": moisture_trend,
                "health_score": health_score,
            }
        finally:
            session.close()

    def calculate_earnings(self, section_id: str, crop_type: str, yield_bushels: float, field_area_acres: float):
        """
        Calculate potential earnings based on predicted yield, crop price, and field area.
        """
        earnings_data = self.earnings_calc.calculate(crop_type, yield_bushels, field_area_acres)
        logger.info(f"Earnings forecast for {section_id}: ${earnings_data['total_revenue']:.2f}")
        return earnings_data

    def generate_growth_reminders(self, section_id: str, crop_type: str, planting_date: str):
        """
        Generate daily reminders and recommended actions based on growth stage.
        """
        planting_date = datetime.fromisoformat(planting_date)
        days_since_planting = (datetime.utcnow() - planting_date).days
        growth_stage = self.growth_tracker.estimate_stage(crop_type, days_since_planting)
        reminders = self.growth_tracker.get_stage_reminders(crop_type, growth_stage)
        logger.info(f"Growth reminders for {section_id} ({growth_stage}): {len(reminders)} tasks")
        return {
            "section_id": section_id,
            "crop_type": crop_type,
            "growth_stage": growth_stage,
            "days_since_planting": days_since_planting,
            "reminders": reminders,
        }

    def rank_field_sections(self, section_ids: list, metric: str = "health_score"):
        """
        Rank field sections by health, yield potential, or earnings forecast.
        """
        rankings = []
        for section_id in section_ids:
            section_analysis = self.analyze_field_section(section_id)
            if section_analysis:
                rankings.append(section_analysis)

        rankings.sort(key=lambda x: x[metric], reverse=True)
        logger.info(f"Field sections ranked by {metric}: {[s['section_id'] for s in rankings]}")
        return rankings

    def generate_farm_report(self, section_ids: list):
        """
        Generate a comprehensive farm health and profitability report.
        """
        sections = []
        for section_id in section_ids:
            analysis = self.analyze_field_section(section_id)
            if analysis:
                sections.append(analysis)

        avg_health = sum(s["health_score"] for s in sections) / len(sections) if sections else 0
        best_section = max(sections, key=lambda x: x["health_score"]) if sections else None
        worst_section = min(sections, key=lambda x: x["health_score"]) if sections else None

        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "total_sections": len(sections),
            "average_health_score": avg_health,
            "best_section": best_section,
            "worst_section": worst_section,
            "sections": sections,
        }
        logger.info(f"Farm report generated. Avg health: {avg_health:.2f}")
        return report


# Singleton instance
smart_farm_ai = SmartFarmAI()
