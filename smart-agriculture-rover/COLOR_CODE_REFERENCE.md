# Farm Health Color Code Reference

## Color Mapping System

The Smart Agriculture Rover uses a 4-color system to visualize field health status across all sections.

### Green - Best Performing Sections
- **Health Score**: 80-100
- **Risk Level**: Excellent
- **Meaning**: Optimal conditions, healthy plants, good moisture, few obstacles
- **Recommended Actions**: Continue monitoring, plan for optimal harvesting
- **Characteristics**:
  - High green coverage (>80%)
  - Low disease presence (<5%)
  - Stable soil moisture
  - Clear paths for rover
  - Expected high yield

### Yellow-Green - Healthy but Under Observation
- **Health Score**: 60-79
- **Risk Level**: Good
- **Meaning**: Generally healthy but needs monitoring, some minor issues
- **Recommended Actions**: Monitor soil moisture closely, check for pests
- **Characteristics**:
  - Good green coverage (50-80%)
  - Low disease presence (5-10%)
  - Moderate moisture variance
  - Few obstacles encountered
  - Expected average yield

### Red - Affected Section Needing Action
- **Health Score**: 40-59
- **Risk Level**: Fair/Poor
- **Meaning**: Section showing stress/disease, requires intervention
- **Recommended Actions**: Increase watering, apply fertilizer, scout for disease
- **Characteristics**:
  - Moderate green coverage (20-50%)
  - Moderate disease presence (10-25%)
  - Low soil moisture
  - Some obstacles
  - Expected below-average yield

### Brown - Poor or Dead Section
- **Health Score**: 0-39
- **Risk Level**: Critical
- **Meaning**: Severely damaged or dead plants, immediate action required
- **Recommended Actions**: Emergency irrigation, inspect immediately, consider replanting
- **Characteristics**:
  - Low green coverage (<20%)
  - High disease presence (>25%)
  - Very low soil moisture
  - Many obstacles
  - Expected very low or zero yield

## Health Score Calculation Breakdown

```
Final Score = (40% Moisture) + (30% Distance) + (30% Obstacles)
```

### Moisture Component (0-100)
```
Optimal: 300-700 units (sensor reading)
• At optimal: 100 points
• Below optimal: -1 per 10 units
• Above optimal: -1 per 10 units
• Bonus: +10 if variance < 50 units
• Penalty: -20 if variance > 300 units

Example: moisture=550, variance=40 → 100 + 10 = 110 → capped at 100
```

### Distance Component (0-100)
```
Distance readings from ultrasonic sensor
• >150 cm: 100 (clear field)
• 100-150 cm: 80 (good)
• 50-100 cm: 60 (moderate)
• 25-50 cm: 40 (close)
• <25 cm: 20 (very close/blocked)
```

### Obstacle Component (0-100)
```
Rate of obstacle encounters
• <5% of readings: 95 (excellent)
• 5-10%: 80 (good)
• 10-20%: 60 (fair)
• >20%: 40 (poor)
```

## Visual Dashboard Layout

### Farm Heatmap View
```
┌─────────────────────────────────────┐
│  FARM OVERVIEW - HEATMAP VIEW       │
├─────────────────────────────────────┤
│                                     │
│   ┌──────┐  ┌──────┐  ┌──────┐    │
│   │  A1  │  │  B1  │  │  C1  │    │
│   │ 🟢   │  │ 🟡   │  │ 🔴   │    │
│   │ 89   │  │ 72   │  │ 52   │    │
│   └──────┘  └──────┘  └──────┘    │
│                                     │
│   ┌──────┐  ┌──────┐  ┌──────┐    │
│   │  A2  │  │  B2  │  │  C2  │    │
│   │ 🟢   │  │ 🟢   │  │ 🟠   │    │
│   │ 85   │  │ 78   │  │ 42   │    │
│   └──────┘  └──────┘  └──────┘    │
│                                     │
│  FARM AVERAGE: 68.2 | STATUS: Good │
└─────────────────────────────────────┘
```

### Section Detail View
```
┌─────────────────────────────────────┐
│  SECTION A1 DETAIL                  │
├─────────────────────────────────────┤
│ Status: 🟢 GREEN (Excellent)        │
│ Health Score: 89/100                │
│                                     │
│ ├─ Soil Moisture: 580/1000 (Opt.)  │
│ ├─ Distance to Obstacles: 145 cm   │
│ ├─ Obstacle Rate: 2/100 (2%)       │
│ └─ Trend: ↑ Improving              │
│                                     │
│ Growth Stage: Mid-Vegetative       │
│ Predicted Yield: 158 bu/ac         │
│ Est. Revenue: $138,240             │
│ Est. Profit: $68,240 (49% ROI)     │
│                                     │
│ Recommended: Monitor closely        │
│             Plan harvest timing     │
└─────────────────────────────────────┘
```

### Alerts Panel
```
┌─────────────────────────────────────┐
│  ACTIVE ALERTS (3)                  │
├─────────────────────────────────────┤
│                                     │
│ 🔴 CRITICAL - Section C3           │
│    Soil moisture critically low      │
│    Action: Irrigate immediately    │
│    Time: 15 mins ago               │
│                                     │
│ 🟠 WARNING - Section B2            │
│    Disease detected (8% coverage)   │
│    Action: Apply fungicide         │
│    Time: 2 hours ago               │
│                                     │
│ 🟡 INFO - Section A1               │
│    Approaching flowering stage      │
│    Action: Monitor pollination      │
│    Time: 1 day ago                 │
│                                     │
└─────────────────────────────────────┘
```

## Color Code Usage in Code

### Frontend (Next.js/TypeScript)
```typescript
const colorMap = {
  'green': {
    bg: 'bg-green-600',
    border: 'border-green-500',
    text: 'text-green-300',
    icon: '🟢',
  },
  'yellow_green': {
    bg: 'bg-yellow-500',
    border: 'border-yellow-400',
    text: 'text-yellow-200',
    icon: '🟡',
  },
  'red': {
    bg: 'bg-red-600',
    border: 'border-red-500',
    text: 'text-red-300',
    icon: '🔴',
  },
  'brown': {
    bg: 'bg-amber-900',
    border: 'border-amber-700',
    text: 'text-amber-200',
    icon: '🟠',
  },
};

// Usage
const section = { color: 'green', health_score: 85 };
const style = colorMap[section.color];
```

### Mobile (React Native)
```javascript
const colorMap = {
  green: '#22c55e',
  yellow_green: '#eab308',
  red: '#ef4444',
  brown: '#92400e',
};

// Usage
<View style={{ backgroundColor: colorMap[section.color] }}>
  <Text>{section.health_score}/100</Text>
</View>
```

### Arduino/Hardware Status
```cpp
// Light indicators
#define LED_GREEN 13
#define LED_YELLOW 12
#define LED_RED 11

void updateStatusLED(int healthScore) {
  if (healthScore >= 80) {
    digitalWrite(LED_GREEN, HIGH);
    digitalWrite(LED_YELLOW, LOW);
    digitalWrite(LED_RED, LOW);
  } else if (healthScore >= 60) {
    digitalWrite(LED_GREEN, LOW);
    digitalWrite(LED_YELLOW, HIGH);
    digitalWrite(LED_RED, LOW);
  } else if (healthScore >= 40) {
    digitalWrite(LED_GREEN, LOW);
    digitalWrite(LED_YELLOW, LOW);
    digitalWrite(LED_RED, HIGH);
  } else {
    digitalWrite(LED_RED, HIGH);
    // Blink to indicate critical
  }
}
```

## Transition Rules

Health scores automatically update as conditions change:

```
Improving Trend (↑)
• +2 points per reading if moisture in range
• +1 point per reading if no new obstacles
• +3 points if disease coverage decreasing

Declining Trend (↓)
• -2 points per reading if moisture out of range
• -2 points per reading for each new obstacle
• -5 points if disease detected

Color Transitions
• Green → Yellow-Green: 79 score (small decline, still good)
• Yellow-Green → Red: 59 score (significant decline, action needed)
• Red → Brown: 39 score (critical state, immediate action)
```

## Alert Thresholds

Alerts are triggered when metrics cross thresholds:

```
CRITICAL 🔴
├─ Soil moisture < 250 (very dry)
├─ Disease coverage > 30%
├─ Obstacle rate > 40%
└─ 5+ consecutive blocked readings

WARNING 🟠
├─ Soil moisture 250-350 (dry)
├─ Disease coverage 15-30%
├─ Obstacle rate 20-40%
└─ Trend declining rapidly

INFO 🟡
├─ Soil moisture 700-800 (slightly wet)
├─ Disease coverage 5-15%
└─ Growth stage milestone reached
```

## Examples by Crop Type

### Corn Field
```
Section A: 85 (🟢 Green)
  - 4 months into growth
  - Peak vegetative stage
  - No major stressors
  - Ready for flowering observation

Section B: 65 (🟡 Yellow-Green)
  - Moderate moisture stress
  - Minor weed pressure
  - Monitor for nutrient needs
  - Apply side-dress nitrogen soon

Section C: 45 (🔴 Red)
  - Low moisture
  - Disease spots detected
  - Consider irrigation
  - Scout for pest damage
```

### Soybean Field
```
Section 1: 88 (🟢 Green)
  - Pod-fill stage
  - Excellent pollination
  - Monitor for late diseases
  - Plan harvest logistics

Section 2: 58 (🔴 Red)
  - Flowering stage stress
  - Low soil moisture
  - Increase watering
  - May reduce yield 20-30%

Section 3: 35 (🟠 Brown)
  - Near harvest
  - Low plant stand
  - Disease pressure significant
  - Expect poor yield
```

## Integration Checklist

- [ ] Implement color display in frontend dashboard
- [ ] Add color indicators to mobile app
- [ ] Create heatmap visualization
- [ ] Set up alert notifications with color codes
- [ ] Add color legend to all farm views
- [ ] Train users on color meanings
- [ ] Configure automated alerts by color
- [ ] Create status reports with color analysis

---

**Reference Version**: 1.0
**Last Updated**: May 2026
**Status**: Ready for Implementation
