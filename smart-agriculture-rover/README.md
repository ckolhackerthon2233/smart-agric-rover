# Smart Agriculture Rover

A complete production-ready smart agriculture rover system built for Raspberry Pi 4 and Arduino Uno.

## Architecture

- **Arduino** handles sensors, motors, ultrasonic obstacle detection, soil moisture, servos, buzzer, HC-05 Bluetooth, and SIM800L SMS.
- **Raspberry Pi** runs a FastAPI backend with SQLite, streaming camera data and exposing REST and WebSocket APIs.
- **Frontend** is a Next.js dashboard built with TypeScript and TailwindCSS.
- **Mobile App** is a React Native Expo experience with dashboard, camera feed, and manual controls.
- **Camera** analysis uses OpenCV and a YOLO-style detection engine for vegetation and disease scanning.

## Folder structure

```text
smart-agriculture-rover/
  backend/
    main.py
    config.py
    database.py
    .env.example
    models/
      sensor.py
    routes/
      sensor_routes.py
      rover_routes.py
      camera_routes.py
    services/
      serial_service.py
      camera_service.py
      sms_service.py
      rover_service.py
    database/
      agriculture.db
  frontend/
    app/
      layout.tsx
      page.tsx
    dashboard/
      page.tsx
    components/
      SensorCard.tsx
      CameraFeed.tsx
      RoverControl.tsx
    globals.css
    package.json
    tsconfig.json
    tailwind.config.ts
    postcss.config.js
    next.config.mjs
  mobile/
    App.tsx
    app/
      dashboard.tsx
      camera.tsx
      control.tsx
    app.json
    package.json
    tsconfig.json
  arduino/
    rover.ino
  camera/
    detect.py
    stream.py
requirements.txt
README.md
```

## Features

- Autonomous field navigation with ultrasonic obstacle avoidance.
- Soil moisture monitoring for multiple field sections.
- Real-time camera analysis with OpenCV detection for plants, leaves, weeds, and disease symptoms.
- Alert engine for low soil moisture, blocked paths, and unhealthy crop areas.
- SMS alarm delivery through SIM800L.
- REST API for sensors, telemetry, rover control, alerts, and camera feeds.
- WebSocket support for live telemetry and camera metadata.
- Live dashboard showing health, alerts, camera feed, and manual rover controls.
- Mobile app with dashboard, camera view, manual control, and alert notifications.
- SQLite storage for sensor history, alerts, and captured camera images.
- Realtime farm health scoring, section heatmap visualization, and field section performance monitoring.
- Manual override commands forwarded from mobile app to Arduino using USB serial.

## Expanded Functionality

### Advanced Farm Intelligence

- **AI Auto Detection Model**: the camera pipeline is designed to support a YOLO-inspired model for plant, weed, disease, and growth stage classification.
- **Model algorithm**: use bounding box detection with confidence scoring, color segmentation, and region aggregation to classify field health.
- **Prediction engine**: infer crop yield based on daily soil moisture trends, obstacle avoidance uptime, plant health detections, and environmental scan frequency.
- **Earnings estimation**: calculate potential revenue using predicted yield, crop price, and field coverage.
- **Plant growth cycle**: track the crop life stage from planting to harvest and generate water, fertilization, pruning, and weed-removal reminders.

### Farm Map and Aerial View

- **Color-coded farm view**:
  - Green = best performing section
  - Yellow-green = healthy but under observation
  - Red = affected section needing immediate action
  - Brown = poor or dead section needing remediation
- **Aerial selection**: allow selecting farm zones by color intensity to inspect the best and worst field sections.
- **Section scoring**: use sensor data and camera analysis together to identify areas with the highest yield potential.

### Mobile App and Dashboard Iteration

- Fully iterate on the mobile app with:
  - dashboard metrics
  - camera feed viewer
  - manual drive controls
  - alerts list
  - field status map
  - farm reminder center
- Extend the dashboard with historical season charts, yield forecast panels, and ROI summaries.
- Add support for push notifications in the mobile app for critical alerts.

## Installation

### 1. Backend

1. Install Python 3.11+.
2. Create a virtual environment.

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

3. Copy environment variables.

```bash
cd backend
copy .env.example .env
```

4. Update `.env` values for your serial port, SIM800L phone number, and camera device index.

5. Start the backend.

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

### 3. Mobile App

```bash
cd mobile
npm install
npm start
```

Open the Expo app, or run on device/emulator.

### 4. Arduino

1. Open `arduino/rover.ino` in the Arduino IDE.
2. Configure pins, Bluetooth, and SIM800L phone number if needed.
3. Upload to Arduino Uno.

## API Endpoints

- `GET /api/sensors` - recent sensor history
- `GET /api/latest` - latest sensor reading
- `GET /api/history` - paginated sensor history
- `GET /api/alerts` - recent alerts
- `POST /api/rover/forward`
- `POST /api/rover/back`
- `POST /api/rover/left`
- `POST /api/rover/right`
- `POST /api/rover/stop`
- `GET /api/camera/latest`
- `GET /api/camera/stream`

### WebSocket

- `ws://localhost:8000/ws/telemetry` - live sensor telemetry
- `ws://localhost:8000/api/camera/ws/camera` - camera frame metadata stream

## Deployment

- Use a Raspberry Pi 4 as the backend host.
- Configure the Arduino USB serial port in `backend/.env`.
- Ensure OpenCV camera device index is correct.
- Run the FastAPI backend with `uvicorn`.
- Deploy the Next.js frontend to Vercel or any static host.
- Run the Expo app locally or publish to Expo.

## Notes

- The backend stores telemetry data in `backend/database/agriculture.db`.
- The camera stream is available via `http://localhost:8000/api/camera/stream`.
- The mobile app uses the Pi backend IP. Update `10.0.0.2` in the mobile screens to match your network.
- SMS functionality uses SIM800L AT commands from Arduino.
- Use `backend/services/camera_service.py` and `camera/detect.py` as the foundation for AI image analysis.

## TODO Roadmap

### AI and Model Improvements

- Train and integrate a YOLOv8 or similar object detection model for plant, weed, disease, and stress detection.
- Add a model pipeline for growth stage classification and yield prediction.
- Implement a confidence-based decision engine for crop health alerts.
- Add a prediction layer for farm earnings based on crop type, expected yield, and market price.

### Farm Lifecycle and Reminders

- Add time-series tracking for each planting cycle.
- Generate daily reminders:
  - water plants
  - inspect weeds
  - fertilize soil
  - monitor pest or disease symptoms
- Track growth stages from planting through flowering to harvest.
- Provide next-action recommendations for each field section.

### Field View and Section Mapping

- Build an aerial farm map with color-coded sections:
  - green for the healthiest areas
  - yellow-green for moderate growth
  - red for stressed or diseased zones
  - brown for failing or dead sections
- Enable selection of top-performing and worst-performing zones.
- Use sensor and camera fusion to grade field productivity.

### Mobile App Iteration

- Add a full alerts center with timeline and action suggestions.
- Add farm section overview and map view.
- Add camera analytics summary and past image gallery.
- Add offline caching for recent telemetry and alerts.

### Production and Scale

- Add authentication and role-based access control.
- Add a scheduled worker for daily model predictions and alerts.
- Add HTTPS and secure API access.
- Add logging, monitoring, and deployment documentation.
- Add remote firmware and configuration management for the rover.
- Add failover and recovery strategies for field deployments.
- Add automated OTA updates for rover firmware and mobile app configuration.

## Smart Farm Vision

This project is meant to evolve beyond a single rover into a farm intelligence system that can:

- track plant phenology and moisture needs per section
- recommend fertilizer and pesticide applications based on AI disease scores
- compare field sections with a heatmap of ROI potential
- generate weekly and monthly yield forecasts using sensor and camera time series
- produce management plans for planting, watering, weeding, and harvesting

### Advanced Business Insights

- Add a farm economics calculator that combines:
  - predicted crop yield
  - commodity price forecasts
  - labor and resource costs
  - projected profit margins
- Add a farm KPI dashboard for:
  - harvest readiness
  - water usage efficiency
  - disease incidence rate
  - field section revenue potential

## Creative Expansion Ideas

- Add a plant-specific growth tracker with custom reminders for each crop type.
- Add a drone or aerial imagery layer for farm-wide health scanning.
- Add predictive irrigation schedules using weather forecasts.
- Add integration with marketplace pricing APIs for dynamic earnings predictions.
- Add multi-rover coordination for larger farms and section-based automation.
- Add seasonal planning modules to compare current growth against past years.
- Add weather-driven alert rules for frost, heat stress, heavy rain, or drought.
- Add a marketplace recommendation engine to match crop cycles with best selling prices.
- Add a field quality scoring system that uses camera color index and soil health metrics.
- Add plant-level yield curves to forecast harvest timing and volume.

## Additional Features to Add

- Section-based task lists for each field zone: watering, weeding, spraying, harvesting.
- Intelligent schedule planner for day-of-planting tasks through harvest operations.
- Mobile app offline mode with cached sensor snapshots and alerts.
- Live farm map with boundary editing and area-specific scoring.
- Integrate additional sensors:
  - ambient temperature
  - humidity
  - soil pH
  - light intensity
  - nitrogen / phosphorus / potassium levels
- Add a farm data export feature for CSV, JSON, and GIS-compatible outputs.
- Add plant health trend charts with anomaly detection and seasonal comparisons.
- Add a “best section” summary panel to highlight green zones and recommend expansion.
- Add a “risk section” panel to show red/brown zones with corrective action steps.
- Add a “growth cycle” timeline that shows planting, vegetative, flowering, fruiting, and harvest stages.

## More Project Directions

- Add a dedicated analytics microservice for ML-powered yield and disease forecasting.
- Add a dataset builder for field images and sensor labels to train the AI model.
- Add synchronization between the rover timeline and farm calendar events.
- Add a recommendation engine for automated crop rotation planning.
- Add a machine learning quality-of-life dashboard summarizing model confidence and accuracy.
- Add integration with cloud storage and backup for camera images and farm records.
- Add a collaborative field management mode for multiple users and roles.
- Add a “farm story” report generator that creates weekly summaries and action plans.
