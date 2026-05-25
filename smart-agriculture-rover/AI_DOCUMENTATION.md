# Smart Agriculture Rover AI Documentation

This document explains the AI and machine learning components of the Smart Agriculture Rover system.

## Architecture Overview

The AI system consists of four main modules:

1. **Detection Module** (`detection.py`) - Plant, weed, and disease detection using color segmentation
2. **Prediction Module** (`prediction.py`) - Yield prediction and earnings forecasting
3. **Farm Health Module** (`farm_health.py`) - Field health scoring and growth stage tracking
4. **Main Orchestrator** (`main.py`) - Unified AI operations coordinator

## Detection Algorithm

### Overview

The detection system uses **color-based segmentation** combined with **contour analysis** to identify:
- Healthy plants (green HSV range)
- Weeds (dark/brown HSV range)
- Disease/stress (red HSV range)

### Algorithm Details

**Step 1: Color Space Conversion**
```
Input: BGR image from camera
→ Convert to HSV color space
Output: HSV image
```

**Step 2: Color Thresholding**
```
For each detection class (plant, weed, disease):
  1. Create a mask using cv2.inRange() with HSV bounds
  2. Each pixel either matches the color range (255) or doesn't (0)
```

**Step 3: Contour Detection**
```
For each mask:
  1. Find contours using cv2.findContours()
  2. Filter by area (min 100 pixels to avoid noise)
  3. Extract bounding boxes
```

**Step 4: Confidence Scoring**
```
confidence = min(1.0, contour_area / 5000)
- Larger contours get higher confidence (up to 1.0)
- Normalized by typical plant size (5000 pixels)
```

### Color Ranges Used

- **Plants (Green)**: H: 25-85, S: 40-255, V: 40-255
- **Weeds (Dark/Brown)**: H: 0-180, S: 0-255, V: 0-50
- **Disease (Red)**: H: 0-10, S: 50-255, V: 50-255

### Health Index Calculation

```
health_index = (green_pct * 100) - (red_pct * 50) - (brown_pct * 75)
health_index = clamp(0, 100)

Where:
  green_pct = percentage of green pixels
  red_pct = percentage of diseased pixels (penalty: -50%)
  brown_pct = percentage of dead pixels (penalty: -75%)
```

## Prediction Algorithm

### Yield Prediction

**Formula:**
```
predicted_yield = baseline_yield 
                × growth_multiplier 
                × (moisture_weight × trend_score 
                   + health_weight × health_multiplier 
                   + growth_weight × growth_multiplier)

Where:
  baseline_yield = crop-specific yield at optimal conditions
  growth_multiplier = stage-specific weight (0.1 to 1.0)
  trend_score = momentum of soil moisture (1.0 + slope/100)
  health_multiplier = normalized health score (0-1)
```

**Weights:**
- Moisture trend: 40% (consistent water availability drives yield)
- Health score: 35% (disease/stress detection)
- Growth stage: 25% (maturity progress)

**Example (Corn):**
```
Baseline: 165 bushels/acre
Growth stage: Mid-vegetative (0.6)
Health: 75/100 (0.75)
Moisture trend: +5 (1.05)

predicted_yield = 165 × 0.6 × (0.4×1.05 + 0.35×0.75 + 0.25×0.6)
                = 165 × 0.6 × 0.724
                = 71.6 bushels/acre
```

### Earnings Calculation

**Formula:**
```
total_revenue = predicted_yield_per_acre × field_area_acres × commodity_price
total_costs = field_area_acres × cost_per_acre
total_profit = total_revenue - total_costs
roi_percentage = (total_profit / total_costs) × 100
```

**Example (Corn on 160 acres):**
```
Predicted yield: 150 bu/ac
Field area: 160 acres
Commodity price: $5.50/bu
Cost per acre: $450

total_revenue = 150 × 160 × 5.50 = $132,000
total_costs = 160 × 450 = $72,000
total_profit = $60,000
ROI = 83.3%
```

## Farm Health Scoring

### Health Score Formula

```
health_score = (moisture_score × 0.40) 
             + (distance_score × 0.30) 
             + (obstacle_score × 0.30)

Result: 0-100
```

### Component Scores

**Moisture Score (0-100):**
- Optimal range: 300-700 (sensor units)
- Outside range: penalty of 1 point per 10 units deviation
- Bonus: +10 for low variance (<50), -20 for high variance (>300)

**Distance Score (0-100):**
- >150 cm: 100 (clear field)
- 100-150 cm: 80
- 50-100 cm: 60
- 25-50 cm: 40
- <25 cm: 20 (obstacle nearby)

**Obstacle Score (0-100):**
- Obstacle rate <5%: 95
- 5-10%: 80
- 10-20%: 60
- >20%: 40

### Risk Classification

```
Score ≥ 85: "excellent"
Score ≥ 70: "good"
Score ≥ 50: "fair"
Score ≥ 30: "poor"
Score < 30: "critical"
```

### Color Mapping

```
Green (best):           health_score >= 80
Yellow-Green (good):    60 <= health_score < 80
Red (affected):         40 <= health_score < 60
Brown (poor):           health_score < 40
```

## Growth Stage Tracking

### Stage Estimation

**Method 1: Days Since Planting**

Corn example:
```
0-14 days:   Seedling
14-40 days:  Early vegetative
40-65 days:  Mid vegetative
65-95 days:  Flowering
95-120 days: Mature fruiting
120-150 days: Harvest
```

**Method 2: Frame Analysis (Green Coverage)**
```
<5% green:   Seedling
5-20%:       Early vegetative
20-50%:      Mid vegetative
50-80%:      Flowering
>80%:        Mature fruiting
```

### Stage-Specific Reminders

Each stage has associated tasks:

**Seedling:**
- Monitor soil moisture closely
- Check for emergence uniformity
- Scout for pests and slugs

**Early Vegetative:**
- Apply pre-emergent if needed
- Monitor for compaction
- Check nitrogen levels

**Flowering:**
- Monitor pollination conditions
- Scout for pest pressure
- Assess water stress

**Mature:**
- Prepare harvesting equipment
- Monitor grain moisture
- Plan storage

## Integration with FastAPI

### Key Endpoints

**POST `/api/ai/analyze-frame`**
- Upload a camera frame for analysis
- Returns: detections, health analysis, growth stage

**GET `/api/ai/section/{section_id}/health`**
- Get health report for a field section
- Returns: health score, risk level, color code, actions

**GET `/api/ai/section/{section_id}/forecast`**
- Forecast yield and earnings
- Returns: yield estimate, revenue, profit, maturity date

**GET `/api/ai/field/ranking`**
- Rank multiple sections by health or yield
- Returns: ranked list with scores

**GET `/api/ai/farm/heatmap`**
- Generate color-coded farm visualization
- Returns: heatmap with colors and scores

## Using the AI System in Your Code

### Python Backend

```python
from backend.ai.utils import ai_analyzer

# Analyze a camera frame
result = ai_analyzer.analyze_camera_frame_full(frame, section_id="A1")

# Get section health
health = ai_analyzer.get_section_health_report("A1")

# Forecast yield
forecast = ai_analyzer.forecast_yield_and_earnings("A1", "corn", "2026-04-01", 160.0)

# Get growth plan
plan = ai_analyzer.get_growth_cycle_plan("A1", "corn", "2026-04-01")
```

### Frontend (Next.js)

```typescript
// Fetch farm heatmap
const response = await fetch('/api/ai/farm/heatmap?section_ids=A1,A2,A3');
const data = await response.json();

// Sections will be color-coded: green, yellow_green, red, brown
data.heatmap.A1.color // "green"
data.heatmap.A1.health_score // 85.5
```

### Mobile App (React Native)

```javascript
// Get growth recommendations
fetch('http://pi-ip:8000/api/ai/crops/recommendations?crop_type=corn&days_since_planting=30')
  .then(r => r.json())
  .then(data => {
    console.log(data.growth_stage); // "mid_vegetative"
    console.log(data.reminders); // Array of tasks
  });
```

## Future Improvements

1. **YOLO Model Integration**: Replace color segmentation with YOLOv8 for more accurate detection
2. **Multi-crop Support**: Expand crop database and growth stage models
3. **Weather Integration**: Incorporate weather forecasts for better predictions
4. **Historical Comparison**: Compare current year with past years' data
5. **Pest/Disease Database**: Integrate with disease identification APIs
6. **Soil Analysis**: Use soil test data to refine nutrient recommendations

## References

- OpenCV Documentation: https://docs.opencv.org/
- HSV Color Space: https://en.wikipedia.org/wiki/HSL_and_HSV
- YOLO: https://github.com/ultralytics/yolov8
- Crop Management: USDA Extension publications
