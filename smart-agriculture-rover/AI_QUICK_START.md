# Smart Agriculture Rover AI - Quick Start Guide

## 🚀 Getting Started with the AI System

This guide will help you quickly understand and use the AI and farm intelligence system.

## What Was Created

### ✅ 5 Core AI Modules
- `backend/ai/main.py` - Main orchestrator
- `backend/ai/detection.py` - Plant/weed/disease detection
- `backend/ai/prediction.py` - Yield and earnings forecasting
- `backend/ai/farm_health.py` - Health scoring and growth tracking
- `backend/ai/utils.py` - Integration utilities

### ✅ 1 API Route Module
- `backend/routes/ai_routes.py` - 9 REST endpoints

### ✅ 3 Documentation Files
- `AI_DOCUMENTATION.md` - Full algorithm documentation
- `AI_IMPLEMENTATION_SUMMARY.md` - System overview
- `COLOR_CODE_REFERENCE.md` - Farm heatmap color guide

### ✅ 1 Examples File
- `EXAMPLES.py` - 8 working code examples

## The Algorithms (Simplified)

### Detection
```
Image → HSV Color → Find Green/Red/Brown → Draw Boxes → Output
```

### Health Score
```
(Moisture 40% + Distance 30% + Obstacles 30%) = Score 0-100
Green (80+) → Yellow (60-79) → Red (40-59) → Brown (0-39)
```

### Yield Prediction
```
Baseline × Growth Stage × (Moisture + Health + Growth Factors)
Result: Bushels per acre
```

### Earnings
```
Yield × Field Area × Crop Price - Field Area × Cost = Profit
```

## Using the System

### 1. Backend API

Start the backend:
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Key Endpoints:**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/ai/analyze-frame` | POST | Analyze camera image |
| `/api/ai/section/{id}/health` | GET | Get section health report |
| `/api/ai/section/{id}/forecast` | GET | Predict yield & earnings |
| `/api/ai/field/ranking` | GET | Rank sections by health |
| `/api/ai/farm/heatmap` | GET | Get color-coded heatmap |
| `/api/ai/farm/report` | GET | Full farm analysis |

### 2. Python Backend Code

```python
from backend.ai.utils import ai_analyzer

# Get farm heatmap
heatmap = ai_analyzer.generate_farm_management_report(["A1", "B1", "C1"])

# Get section health
health = ai_analyzer.get_section_health_report("A1")

# Forecast yield
forecast = ai_analyzer.forecast_yield_and_earnings("A1", "corn", "2026-04-01", 160)

# Get growth plan
plan = ai_analyzer.get_growth_cycle_plan("A1", "corn", "2026-04-01")
```

### 3. Frontend Dashboard

```typescript
// Get farm heatmap
const response = await fetch('/api/ai/farm/heatmap?section_ids=A1,B1,C1');
const heatmap = await response.json();

// Render colors
heatmap.heatmap.A1.color; // "green"
heatmap.heatmap.B1.color; // "yellow_green"
heatmap.heatmap.C1.color; // "red"
```

### 4. Mobile App

```javascript
// Get recommendations
const recs = await fetch('http://pi-ip:8000/api/ai/crops/recommendations?crop_type=corn&days_since_planting=45')
  .then(r => r.json());

// Display tasks
recs.reminders.forEach(reminder => {
  console.log(reminder.task);
});
```

### 5. Run Examples

```bash
python EXAMPLES.py
```

This runs 8 demonstrations of the AI system:
1. Health scoring
2. Yield prediction
3. Earnings calculation
4. Growth reminders
5. Color analysis
6. Section ranking
7. Plant detection
8. Complete workflow

## Key Features

### 🟢 Detection
- Identifies plants, weeds, and diseases
- Returns confidence scores and bounding boxes
- Analyzes color composition for health

### 📊 Health Scoring
- Combines soil moisture, distance, and obstacles
- Produces 0-100 score
- Maps to 4-color visualization (green/yellow/red/brown)

### 📈 Yield Prediction
- Uses growth stage and sensor trends
- Predicts final yield in bushels/acre
- Supports multiple crop types

### 💰 Earnings Forecast
- Calculates revenue from yield
- Subtracts production costs
- Shows ROI percentage

### 🌱 Growth Tracking
- Estimates current growth stage
- Provides stage-specific reminders
- Recommends irrigation and fertilizer

### 🗺️ Farm Mapping
- Color-codes sections by health
- Ranks sections by performance
- Generates heatmaps

## Color System Quick Reference

| Color | Score | Meaning | Action |
|-------|-------|---------|--------|
| 🟢 Green | 80-100 | Excellent | Monitor, harvest |
| 🟡 Yellow | 60-79 | Good | Watch closely |
| 🔴 Red | 40-59 | Poor | Intervene soon |
| 🟠 Brown | 0-39 | Critical | Emergency action |

## Data Flow

```
Arduino Sensors
    ↓
Serial → Raspberry Pi
    ↓
Backend (FastAPI)
    ↓
AI Analysis
├─ Detection: Camera image
├─ Health Score: Sensor data
├─ Yield Prediction: History + stage
├─ Earnings: Yield + prices
└─ Recommendations: All above
    ↓
Database (SQLite)
    ↓
Frontend Dashboard / Mobile App
```

## Common Use Cases

### Case 1: Monitor Field Health
```python
health = ai_analyzer.get_section_health_report("North_Field_A1")
print(f"Health: {health['health_score']}")
print(f"Color: {health['color_code']}")
print(f"Actions: {health['recommended_actions']}")
```

### Case 2: Check Growth Progress
```python
plan = ai_analyzer.get_growth_cycle_plan("North_Field_A1", "corn", "2026-04-01")
print(f"Stage: {plan['growth_stage']}")
print(f"Days: {plan['days_since_planting']}")
for reminder in plan['reminders']:
    print(f"- {reminder['task']}")
```

### Case 3: Estimate Profit
```python
forecast = ai_analyzer.forecast_yield_and_earnings("North_Field_A1", "corn", "2026-04-01", 160)
earnings = forecast['earnings_forecast']
print(f"Revenue: ${earnings['total_revenue']:,}")
print(f"Profit: ${earnings['total_profit']:,}")
print(f"ROI: {earnings['roi_percentage']:.1f}%")
```

### Case 4: Create Farm Heatmap
```python
heatmap = ai_analyzer.rank_sections_by_metric(["A1", "B1", "C1"], "health_score")
for section in heatmap:
    print(f"{section['section_id']}: {section['color_code']}")
```

## File Locations

```
smart-agriculture-rover/
├── backend/
│   ├── ai/
│   │   ├── main.py              ← Main AI orchestrator
│   │   ├── detection.py         ← Plant detection
│   │   ├── prediction.py        ← Yield prediction
│   │   ├── farm_health.py       ← Health scoring
│   │   └── utils.py             ← Integration utils
│   └── routes/
│       └── ai_routes.py         ← API endpoints
├── AI_DOCUMENTATION.md          ← Full documentation
├── AI_IMPLEMENTATION_SUMMARY.md  ← System summary
├── COLOR_CODE_REFERENCE.md      ← Color mapping guide
└── EXAMPLES.py                  ← Working examples
```

## Integration Checklist

- [ ] Backend running on Raspberry Pi
- [ ] Database populated with sensor data
- [ ] Camera working and connected
- [ ] Try `http://pi:8000/api/ai/health/color-map`
- [ ] Run `python EXAMPLES.py`
- [ ] Test API endpoints with curl or Postman
- [ ] Integrate heatmap into frontend
- [ ] Add color legend to dashboard
- [ ] Create mobile alerts for critical sections
- [ ] Deploy frontend dashboard
- [ ] Deploy mobile app
- [ ] Train users on color meanings
- [ ] Set up automated daily reports

## Troubleshooting

### "No data for section"
- Make sure Arduino is sending sensor data
- Check serial connection
- Verify database has records

### "Invalid image format"
- Use JPG or PNG images
- Check image dimensions (should be reasonable)
- Verify OpenCV is installed

### "Detection returning empty"
- Check camera is working
- Verify HSV color ranges match your lighting
- Try adjusting confidence threshold

### "Health score always low"
- Calibrate soil moisture sensor
- Check obstacle distance readings
- Verify sensor values are in expected range

## Next Steps

1. **Read Full Documentation**: See `AI_DOCUMENTATION.md` for algorithms
2. **Run Examples**: Execute `python EXAMPLES.py`
3. **Test API**: Try endpoints manually
4. **Integrate Frontend**: Add heatmap to dashboard
5. **Deploy**: Move to production environment

## Support Files

- **Algorithm Details**: `AI_DOCUMENTATION.md`
- **Implementation Overview**: `AI_IMPLEMENTATION_SUMMARY.md`
- **Color Meanings**: `COLOR_CODE_REFERENCE.md`
- **Code Examples**: `EXAMPLES.py`
- **Main Orchestrator**: `backend/ai/main.py`

## What Each Module Does

### `main.py` - Orchestrator
The brain of the system. Coordinates all AI operations:
- Frame analysis
- Section health analysis
- Yield forecasting
- Report generation

### `detection.py` - Computer Vision
Analyzes images to find plants, weeds, diseases:
- HSV color segmentation
- Contour detection
- Health index calculation
- Growth stage estimation

### `prediction.py` - Forecasting
Predicts future yields and earnings:
- Yield calculation engine
- Earnings calculator
- Crop rotation advisor
- Planting schedule optimizer

### `farm_health.py` - Scoring & Tracking
Evaluates field conditions and plant lifecycle:
- Health score algorithm
- Risk classification
- Color mapping
- Growth stage tracking
- Recommendation engine

### `utils.py` - Integration Layer
Makes AI easy to use in FastAPI:
- Unified interface
- Direct route methods
- Error handling
- Result formatting

## API Response Example

**GET `/api/ai/section/A1/health`**

```json
{
  "section_id": "A1",
  "health_score": 85.5,
  "risk_level": "good",
  "color_code": "green",
  "metrics": {
    "soil_moisture_avg": 550,
    "soil_moisture_min": 480,
    "soil_moisture_max": 620,
    "distance_avg": 120,
    "obstacle_events": 2,
    "total_readings": 100
  },
  "recommended_actions": [
    "Monitor soil moisture closely",
    "Check for pests"
  ]
}
```

## That's It!

You now have a complete AI-powered farm intelligence system. Start with running the examples, then integrate with your dashboard and mobile app.

**For questions, refer to `AI_DOCUMENTATION.md`**

---

**Version**: 1.0
**Date**: May 2026
**Status**: ✅ Ready to Use
