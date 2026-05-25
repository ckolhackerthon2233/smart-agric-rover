import logging
from datetime import datetime

logger = logging.getLogger("farm_health")
logger.setLevel(logging.INFO)


class FarmHealthScorer:
    """
    Score field section health on a 0-100 scale using sensor and camera data.
    Map health scores to color codes for visualization.
    """

    # Thresholds for optimal conditions
    OPTIMAL_MOISTURE_MIN = 300
    OPTIMAL_MOISTURE_MAX = 700
    OPTIMAL_DISTANCE_MIN = 50  # cm
    MAX_OBSTACLE_EVENTS = 3  # per week

    def calculate_health_score(self, metrics):
        """
        Calculate health score using weighted factors:
        - Soil moisture: 40%
        - Distance readings (proximity): 30%
        - Obstacle avoidance: 30%
        """
        moisture_score = self._score_moisture(
            metrics.get("soil_moisture_avg", 500),
            metrics.get("soil_moisture_min", 300),
            metrics.get("soil_moisture_max", 700),
        )

        distance_score = self._score_distance(metrics.get("distance_avg", 100))
        obstacle_score = self._score_obstacles(metrics.get("obstacle_events", 0), metrics.get("total_readings", 100))

        # Weighted average
        health_score = (moisture_score * 0.40) + (distance_score * 0.30) + (obstacle_score * 0.30)
        logger.debug(f"Health score: moisture={moisture_score:.1f}, distance={distance_score:.1f}, obstacle={obstacle_score:.1f} => {health_score:.1f}")
        return round(health_score, 2)

    def _score_moisture(self, avg, min_val, max_val):
        """Score soil moisture. Optimal is OPTIMAL_MOISTURE_MIN to MAX."""
        # Penalty if outside range
        if avg < self.OPTIMAL_MOISTURE_MIN:
            score = 50 - (self.OPTIMAL_MOISTURE_MIN - avg) / 10
        elif avg > self.OPTIMAL_MOISTURE_MAX:
            score = 50 - (avg - self.OPTIMAL_MOISTURE_MAX) / 10
        else:
            score = 100

        # Bonus if stable (low variance)
        variance = max_val - min_val
        if variance < 50:
            score += 10
        elif variance > 300:
            score -= 20

        return max(0, min(100, score))

    def _score_distance(self, avg_distance):
        """Score based on average distance to obstacles. Higher distance is better."""
        if avg_distance > 150:
            return 100
        elif avg_distance > 100:
            return 80
        elif avg_distance > 50:
            return 60
        elif avg_distance > 25:
            return 40
        else:
            return 20

    def _score_obstacles(self, obstacle_events, total_readings):
        """Score based on how often obstacles are encountered."""
        if total_readings == 0:
            return 50
        obstacle_rate = obstacle_events / total_readings
        if obstacle_rate < 0.05:
            return 95
        elif obstacle_rate < 0.1:
            return 80
        elif obstacle_rate < 0.2:
            return 60
        else:
            return 40

    def classify_risk_level(self, health_score):
        """Classify risk level based on health score."""
        if health_score >= 85:
            return "excellent"
        elif health_score >= 70:
            return "good"
        elif health_score >= 50:
            return "fair"
        elif health_score >= 30:
            return "poor"
        else:
            return "critical"

    def map_health_to_color(self, health_score):
        """Map health score to field visualization color."""
        if health_score >= 80:
            return "green"  # Best performing
        elif health_score >= 60:
            return "yellow_green"  # Healthy but under observation
        elif health_score >= 40:
            return "red"  # Affected section needing action
        else:
            return "brown"  # Poor or dead section

    def get_recommended_actions(self, health_score, risk_level):
        """Get recommended actions based on risk level."""
        actions_by_risk = {
            "excellent": ["Continue monitoring", "Plan for optimal harvesting"],
            "good": ["Monitor soil moisture closely", "Check for pests"],
            "fair": ["Increase watering frequency", "Apply fertilizer", "Scout for disease"],
            "poor": ["Increase watering immediately", "Consider irrigation", "Apply pest/disease control"],
            "critical": ["Emergency irrigation required", "Inspect field immediately", "Consider crop replanting"],
        }
        return actions_by_risk.get(risk_level, [])


class GrowthStageTracker:
    """
    Track crop growth stages and generate stage-specific reminders and recommendations.
    """

    CROP_GROWTH_STAGES = {
        "corn": {
            "seedling": (0, 14),
            "early_vegetative": (14, 40),
            "mid_vegetative": (40, 65),
            "flowering": (65, 95),
            "mature_fruiting": (95, 120),
            "harvest": (120, 150),
        },
        "soybean": {
            "seedling": (0, 10),
            "early_vegetative": (10, 35),
            "flowering": (35, 65),
            "pod_fill": (65, 100),
            "mature": (100, 110),
            "harvest": (110, 130),
        },
        "wheat": {
            "germination": (0, 5),
            "seedling": (5, 30),
            "tillering": (30, 60),
            "booting": (60, 80),
            "heading": (80, 100),
            "maturity": (100, 150),
        },
    }

    STAGE_REMINDERS = {
        "seedling": [
            "Monitor soil moisture closely",
            "Check for emergence uniformity",
            "Scout for pests and slugs",
        ],
        "early_vegetative": [
            "Apply pre-emergent if needed",
            "Monitor for compaction",
            "Check nitrogen levels",
        ],
        "mid_vegetative": [
            "Apply side-dress nitrogen",
            "Scout for disease and insects",
            "Ensure adequate moisture",
        ],
        "flowering": [
            "Monitor pollination conditions",
            "Scout for pest pressure",
            "Assess water stress",
            "Take tissue samples for nutrient analysis",
        ],
        "pod_fill": ["Monitor water availability", "Scout for pod diseases", "Plan harvest timing"],
        "mature": ["Monitor for test weight", "Plan harvest date", "Scout for diseases"],
        "mature_fruiting": ["Prepare harvesting equipment", "Monitor grain moisture", "Plan storage"],
        "harvest": ["Begin harvest operations", "Monitor yield", "Collect data for next season"],
    }

    def __init__(self):
        logger.info("GrowthStageTracker initialized")

    def estimate_stage(self, crop_type, days_since_planting):
        """Estimate current growth stage based on days since planting."""
        stages = self.CROP_GROWTH_STAGES.get(crop_type, {})
        for stage, (min_days, max_days) in stages.items():
            if min_days <= days_since_planting < max_days:
                return stage
        return "unknown"

    def get_stage_reminders(self, crop_type, growth_stage):
        """Get recommended tasks for the current growth stage."""
        reminders = self.STAGE_REMINDERS.get(growth_stage, [])
        return [
            {
                "task": reminder,
                "priority": self._get_priority(growth_stage),
                "due_date": None,
            }
            for reminder in reminders
        ]

    def _get_priority(self, stage):
        """Determine priority based on growth stage."""
        critical_stages = ["flowering", "pod_fill", "harvest"]
        if stage in critical_stages:
            return "high"
        elif stage in ["seedling", "early_vegetative"]:
            return "medium"
        else:
            return "low"

    def get_irrigation_recommendation(self, crop_type, growth_stage, soil_moisture, recent_rainfall):
        """Get irrigation recommendation based on stage and soil conditions."""
        stage_water_needs = {
            "seedling": 0.5,
            "early_vegetative": 0.6,
            "mid_vegetative": 0.8,
            "flowering": 1.0,  # Peak water demand
            "pod_fill": 0.9,
            "mature": 0.4,
        }

        water_need = stage_water_needs.get(growth_stage, 0.5)
        available_water = soil_moisture - 300  # 300 is minimum threshold

        if available_water < (water_need * 100):
            return {
                "recommendation": "irrigation_needed",
                "urgency": "high" if available_water < 50 else "medium",
                "estimated_water_inches": 1.0 * water_need,
            }
        else:
            return {
                "recommendation": "monitor",
                "urgency": "low",
                "estimated_water_inches": 0.0,
            }

    def get_fertilizer_recommendation(self, crop_type, growth_stage):
        """Get fertilizer application recommendations."""
        stage_nutrient_needs = {
            "corn": {
                "seedling": {"N": 30, "P": 10, "K": 10},
                "early_vegetative": {"N": 80, "P": 20, "K": 20},
                "mid_vegetative": {"N": 150, "P": 30, "K": 50},
                "flowering": {"N": 50, "P": 10, "K": 30},
            },
            "soybean": {
                "seedling": {"N": 0, "P": 20, "K": 20},
                "early_vegetative": {"N": 0, "P": 20, "K": 20},
                "flowering": {"N": 0, "P": 30, "K": 40},
                "pod_fill": {"N": 0, "P": 20, "K": 30},
            },
        }

        needs = stage_nutrient_needs.get(crop_type, {}).get(growth_stage, {"N": 0, "P": 0, "K": 0})
        return {
            "stage": growth_stage,
            "nitrogen_lbs_per_acre": needs.get("N", 0),
            "phosphorus_lbs_per_acre": needs.get("P", 0),
            "potassium_lbs_per_acre": needs.get("K", 0),
            "apply_now": needs.get("N", 0) > 0 or needs.get("P", 0) > 0 or needs.get("K", 0) > 0,
        }
