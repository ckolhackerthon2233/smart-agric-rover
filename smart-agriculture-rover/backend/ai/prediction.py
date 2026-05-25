import logging
import numpy as np
from datetime import datetime

logger = logging.getLogger("prediction")
logger.setLevel(logging.INFO)


class YieldPredictor:
    """
    Predict crop yield based on sensor trends, health scores, and growth stage.
    Uses a regression-based heuristic model.
    """

    # Crop-specific baseline yields (acre) at optimal conditions
    CROP_BASELINES = {
        "corn": 165,  # acre
        "soybean": 48,  # acre
        "wheat": 45,  # acre
        "rice": 60,  # cwt/acre
        "cotton": 1500,  # lbs/acre
    }

    # Growth stage multipliers
    GROWTH_STAGE_WEIGHTS = {
        "seedling": 0.1,
        "early_vegetative": 0.3,
        "mid_vegetative": 0.6,
        "flowering": 0.8,
        "mature_fruiting": 1.0,
    }

    def __init__(self):
        self.moisture_weight = 0.4
        self.health_weight = 0.35
        self.growth_weight = 0.25
        logger.info("YieldPredictor initialized")

    def calculate_trend(self, values):
        """
        Calculate trend (slope) of a time series.
        Positive = improving, negative = declining.
        """
        if len(values) < 2:
            return 0
        values = np.array(values, dtype=float)
        x = np.arange(len(values))
        if np.std(x) == 0:
            return 0
        return np.polyfit(x, values, 1)[0]

    def predict(self, crop_type, growth_stage, moisture_trend, health_score, days_since_planting):
        """
        Predict final yield using weighted factors.
        """
        baseline = self.CROP_BASELINES.get(crop_type, 100)
        growth_multiplier = self.GROWTH_STAGE_WEIGHTS.get(growth_stage, 0.5)

        # Normalize health score (0-100) to a multiplier
        health_multiplier = health_score / 100.0

        # Trend score: positive trend boosts yield, negative trend reduces it
        trend_score = max(0, 1.0 + (moisture_trend / 100.0))

        # Calculate weighted yield prediction
        predicted_yield = (
            baseline
            * growth_multiplier
            * (
                self.moisture_weight * trend_score
                + self.health_weight * health_multiplier
                + self.growth_weight * growth_multiplier
            )
        )

        logger.info(
            f"Yield prediction: {crop_type}, {growth_stage}, "
            f"trend={moisture_trend:.2f}, health={health_score:.2f} => {predicted_yield:.1f}"
        )
        return round(predicted_yield, 2)

    def estimate_maturity_date(self, crop_type, planting_date):
        """Estimate expected maturity/harvest date based on crop type."""
        DAYS_TO_MATURITY = {
            "corn": 120,
            "soybean": 110,
            "wheat": 150,
            "rice": 130,
            "cotton": 160,
        }
        days = DAYS_TO_MATURITY.get(crop_type, 120)
        planting = datetime.fromisoformat(planting_date) if isinstance(planting_date, str) else planting_date
        maturity = planting.timestamp() + (days * 86400)
        return datetime.fromtimestamp(maturity).isoformat()


class EarningsCalculator:
    """
    Calculate estimated revenue and profit from predicted yield.
    """

    # Commodity prices (example market prices)
    CROP_PRICES = {
        "corn": 5.50,  # $/bushel
        "soybean": 13.00,  # $/bushel
        "wheat": 8.50,  # $/bushel
        "rice": 15.00,  # $/cwt
        "cotton": 0.85,  # $/lb
    }

    # Production costs
    PRODUCTION_COSTS = {
        "corn": 450,  # $/acre
        "soybean": 400,  # $/acre
        "wheat": 350,  # $/acre
        "rice": 550,  # $/acre
        "cotton": 600,  # $/acre
    }

    def __init__(self):
        logger.info("EarningsCalculator initialized")

    def calculate(self, crop_type, yield_bushels, field_area_acres, price_override=None, cost_override=None):
        """
        Calculate total revenue, costs, and profit.
        """
        price = price_override or self.CROP_PRICES.get(crop_type, 5.0)
        cost_per_acre = cost_override or self.PRODUCTION_COSTS.get(crop_type, 400)

        total_yield = yield_bushels * field_area_acres
        total_revenue = total_yield * price
        total_costs = field_area_acres * cost_per_acre
        total_profit = total_revenue - total_costs
        roi_pct = (total_profit / total_costs * 100) if total_costs > 0 else 0

        result = {
            "crop_type": crop_type,
            "field_area_acres": field_area_acres,
            "yield_per_acre": yield_bushels,
            "total_yield": total_yield,
            "price_per_unit": price,
            "total_revenue": total_revenue,
            "cost_per_acre": cost_per_acre,
            "total_costs": total_costs,
            "total_profit": total_profit,
            "roi_percentage": roi_pct,
        }

        logger.info(
            f"Earnings forecast: {crop_type} on {field_area_acres} acres => "
            f"${total_revenue:.2f} revenue, ${total_profit:.2f} profit, {roi_pct:.1f}% ROI"
        )
        return result

    def compare_sections(self, sections_data):
        """
        Compare earnings across multiple field sections.
        """
        comparisons = []
        for section in sections_data:
            earnings = self.calculate(
                section["crop_type"],
                section["predicted_yield"],
                section["area_acres"],
            )
            comparisons.append({"section_id": section["section_id"], "earnings": earnings})

        comparisons.sort(key=lambda x: x["earnings"]["total_profit"], reverse=True)
        return comparisons


class SkipYieldOptimizer:
    """
    Optimize planting schedule and crop rotation to maximize yield and profit.
    """

    def recommend_crop_rotation(self, section_history):
        """
        Recommend next crop based on soil health and previous yields.
        """
        crop_performance = {}
        for record in section_history:
            crop = record.get("crop_type")
            yield_val = record.get("predicted_yield", 0)
            if crop not in crop_performance:
                crop_performance[crop] = []
            crop_performance[crop].append(yield_val)

        recommendations = {}
        for crop, yields in crop_performance.items():
            avg_yield = sum(yields) / len(yields) if yields else 0
            recommendations[crop] = {
                "avg_yield": avg_yield,
                "recommendation": "continue" if avg_yield > 100 else "consider alternative",
            }

        return recommendations

    def optimize_planting_dates(self, crop_type, region_climate_data):
        """
        Recommend optimal planting dates based on region climate patterns.
        """
        # Simplified; in production, integrate with local weather services
        planting_windows = {
            "corn": "April 15 - May 30",
            "soybean": "May 1 - June 15",
            "wheat": "September 15 - October 31",
            "rice": "April 1 - May 15",
            "cotton": "April 15 - May 30",
        }
        return planting_windows.get(crop_type, "contact local agronomist")
