"""
Example usage of the Smart Agriculture Rover AI system.
Run these examples to test the AI functionality.
"""

from datetime import datetime, timedelta
from backend.ai.utils import ai_analyzer
from backend.ai.detection import PlantDetectionModel
from backend.ai.prediction import YieldPredictor, EarningsCalculator
from backend.ai.farm_health import FarmHealthScorer, GrowthStageTracker
import cv2
import numpy as np


def example_1_health_scoring():
    """
    Example 1: Calculate health score for a field section.
    """
    print("\n=== EXAMPLE 1: Field Health Scoring ===")

    # Simulate sensor data
    sensor_metrics = {
        "soil_moisture_avg": 550,  # Within optimal range (300-700)
        "soil_moisture_min": 480,
        "soil_moisture_max": 620,
        "distance_avg": 120,  # Good distance from obstacles
        "obstacle_events": 2,
        "total_readings": 100,
    }

    scorer = FarmHealthScorer()
    health_score = scorer.calculate_health_score(sensor_metrics)
    risk_level = scorer.classify_risk_level(health_score)
    color_code = scorer.map_health_to_color(health_score)
    actions = scorer.get_recommended_actions(health_score, risk_level)

    print(f"Health Score: {health_score}/100")
    print(f"Risk Level: {risk_level}")
    print(f"Color Code: {color_code}")
    print(f"Recommended Actions: {actions}")


def example_2_yield_prediction():
    """
    Example 2: Predict crop yield based on growth and conditions.
    """
    print("\n=== EXAMPLE 2: Yield Prediction ===")

    predictor = YieldPredictor()

    # Parameters
    crop_type = "corn"
    growth_stage = "mid_vegetative"
    moisture_trend = 5.2  # Positive trend (improving)
    health_score = 75.0
    days_since_planting = 50

    # Predict yield
    predicted_yield = predictor.predict(crop_type, growth_stage, moisture_trend, health_score, days_since_planting)
    maturity_date = predictor.estimate_maturity_date(crop_type, datetime.utcnow() - timedelta(days=days_since_planting))

    print(f"Crop: {crop_type}")
    print(f"Growth Stage: {growth_stage}")
    print(f"Days Since Planting: {days_since_planting}")
    print(f"Predicted Yield: {predicted_yield} bushels/acre")
    print(f"Estimated Maturity: {maturity_date}")


def example_3_earnings_forecast():
    """
    Example 3: Calculate potential earnings from predicted yield.
    """
    print("\n=== EXAMPLE 3: Earnings Forecast ===")

    calculator = EarningsCalculator()

    # Parameters
    crop_type = "corn"
    predicted_yield = 150  # bushels/acre
    field_area = 320  # acres

    # Calculate earnings
    earnings = calculator.calculate(crop_type, predicted_yield, field_area)

    print(f"Field: {field_area} acres of {crop_type}")
    print(f"Predicted Yield: {predicted_yield} bu/ac")
    print(f"Total Yield: {earnings['total_yield']} bushels")
    print(f"Price/Unit: ${earnings['price_per_unit']}")
    print(f"Total Revenue: ${earnings['total_revenue']:,.2f}")
    print(f"Total Costs: ${earnings['total_costs']:,.2f}")
    print(f"Total Profit: ${earnings['total_profit']:,.2f}")
    print(f"ROI: {earnings['roi_percentage']:.1f}%")


def example_4_growth_reminders():
    """
    Example 4: Get growth stage reminders and recommendations.
    """
    print("\n=== EXAMPLE 4: Growth Cycle Reminders ===")

    tracker = GrowthStageTracker()

    crop_type = "corn"
    days_since_planting = 45

    # Estimate stage
    growth_stage = tracker.estimate_stage(crop_type, days_since_planting)

    # Get reminders
    reminders = tracker.get_stage_reminders(crop_type, growth_stage)

    # Get irrigation recommendation
    irrigation = tracker.get_irrigation_recommendation(crop_type, growth_stage, 550, 0)

    # Get fertilizer recommendation
    fertilizer = tracker.get_fertilizer_recommendation(crop_type, growth_stage)

    print(f"Crop: {crop_type}")
    print(f"Days Since Planting: {days_since_planting}")
    print(f"Current Stage: {growth_stage}")
    print(f"\nReminders ({len(reminders)} tasks):")
    for reminder in reminders:
        print(f"  - {reminder['task']} ({reminder['priority']} priority)")
    print(f"\nIrrigation Recommendation: {irrigation['recommendation']}")
    print(f"Water Need: {irrigation['estimated_water_inches']} inches")
    print(f"\nFertilizer Recommendation:")
    print(f"  - N: {fertilizer['nitrogen_lbs_per_acre']} lbs/acre")
    print(f"  - P: {fertilizer['phosphorus_lbs_per_acre']} lbs/acre")
    print(f"  - K: {fertilizer['potassium_lbs_per_acre']} lbs/acre")


def example_5_color_health_analysis():
    """
    Example 5: Analyze image colors for plant health.
    """
    print("\n=== EXAMPLE 5: Color-Based Health Analysis ===")

    # Create a sample image (in real usage, load from camera)
    # This creates a mostly green image to simulate a healthy field
    image = np.zeros((480, 640, 3), dtype=np.uint8)
    image[:, :] = [50, 150, 50]  # Green in BGR

    # Add some red spots to simulate disease
    cv2.circle(image, (200, 200), 20, (0, 0, 255), -1)
    cv2.circle(image, (400, 300), 15, (0, 0, 255), -1)

    # Analyze
    model = PlantDetectionModel()
    health = model.analyze_health_by_color(image)
    growth_stage = model.get_growth_stage_from_frame(image)

    print(f"Health Index: {health['health_index']:.1f}/100")
    print(f"Green Coverage: {health['green_coverage_pct']:.1f}%")
    print(f"Disease Coverage: {health['disease_coverage_pct']:.1f}%")
    print(f"Dead Coverage: {health['dead_coverage_pct']:.1f}%")
    print(f"Estimated Growth Stage: {growth_stage}")


def example_6_farm_ranking():
    """
    Example 6: Rank multiple field sections by health.
    """
    print("\n=== EXAMPLE 6: Farm Section Ranking ===")

    sections = ["Section_A", "Section_B", "Section_C"]

    # Simulate health data for each section
    health_data = {
        "Section_A": 85,
        "Section_B": 65,
        "Section_C": 45,
    }

    scorer = FarmHealthScorer()

    print("Field Section Ranking (by Health Score):\n")
    ranking = sorted(health_data.items(), key=lambda x: x[1], reverse=True)
    for i, (section, score) in enumerate(ranking, 1):
        risk = scorer.classify_risk_level(score)
        color = scorer.map_health_to_color(score)
        print(f"{i}. {section}: {score}/100 ({risk}) - {color}")


def example_7_detection():
    """
    Example 7: Run plant/weed/disease detection on an image.
    """
    print("\n=== EXAMPLE 7: Plant Detection ===")

    # Create a sample image with different colored regions
    image = np.zeros((480, 640, 3), dtype=np.uint8)

    # Green region (healthy plants)
    cv2.rectangle(image, (50, 50), (200, 200), (50, 150, 50), -1)

    # Brown region (weeds)
    cv2.rectangle(image, (250, 50), (400, 200), (50, 50, 50), -1)

    # Red region (disease)
    cv2.rectangle(image, (450, 50), (600, 200), (0, 0, 200), -1)

    # Run detection
    model = PlantDetectionModel()
    detections = model.detect(image, confidence_threshold=0.3)

    print(f"Total Detections: {len(detections)}\n")
    for i, detection in enumerate(detections):
        print(f"Detection {i+1}:")
        print(f"  Label: {detection['label']}")
        print(f"  Confidence: {detection['confidence']:.2f}")
        print(f"  Area: {detection['area']} pixels")
        print(f"  BBox: {detection['bbox']}")


def example_8_complete_workflow():
    """
    Example 8: Complete end-to-end farm analysis workflow.
    """
    print("\n=== EXAMPLE 8: Complete Farm Analysis Workflow ===")

    section_id = "North_Field_A1"
    crop_type = "corn"
    planting_date = (datetime.utcnow() - timedelta(days=60)).isoformat()
    field_area = 160.0

    print(f"Analyzing {section_id}...")
    print(f"Crop: {crop_type}, Planted: {planting_date}\n")

    # Step 1: Get health report
    print("1. Field Health Report")
    # (In real usage, this would query actual sensor data)
    sensor_metrics = {
        "soil_moisture_avg": 550,
        "soil_moisture_min": 480,
        "soil_moisture_max": 620,
        "distance_avg": 120,
        "obstacle_events": 2,
        "total_readings": 100,
    }
    scorer = FarmHealthScorer()
    health_score = scorer.calculate_health_score(sensor_metrics)
    print(f"   Health Score: {health_score}/100")
    print(f"   Risk Level: {scorer.classify_risk_level(health_score)}\n")

    # Step 2: Estimate growth stage
    print("2. Growth Stage Analysis")
    tracker = GrowthStageTracker()
    days_since = 60
    stage = tracker.estimate_stage(crop_type, days_since)
    print(f"   Growth Stage: {stage}")
    print(f"   Days Since Planting: {days_since}\n")

    # Step 3: Predict yield
    print("3. Yield & Earnings Forecast")
    predictor = YieldPredictor()
    yield_pred = predictor.predict(crop_type, stage, 5.2, health_score, days_since)
    print(f"   Predicted Yield: {yield_pred} bu/ac")

    calculator = EarningsCalculator()
    earnings = calculator.calculate(crop_type, yield_pred, field_area)
    print(f"   Total Revenue: ${earnings['total_revenue']:,.2f}")
    print(f"   Total Profit: ${earnings['total_profit']:,.2f}")
    print(f"   ROI: {earnings['roi_percentage']:.1f}%\n")

    # Step 4: Growth reminders
    print("4. Recommended Actions")
    reminders = tracker.get_stage_reminders(crop_type, stage)
    for reminder in reminders[:3]:
        print(f"   - {reminder['task']}")

    print("\n✓ Analysis complete!")


if __name__ == "__main__":
    print("Smart Agriculture Rover AI Examples")
    print("=" * 50)

    example_1_health_scoring()
    example_2_yield_prediction()
    example_3_earnings_forecast()
    example_4_growth_reminders()
    example_5_color_health_analysis()
    example_6_farm_ranking()
    example_7_detection()
    example_8_complete_workflow()

    print("\n" + "=" * 50)
    print("All examples completed!")
