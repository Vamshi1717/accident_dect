# Phase 2: Backend - Accident Detection API

## Overview

FastAPI-based backend service that bridges the Android application and the CNN accident detection model. Receives real-time sensor data, performs ML inference, and triggers emergency alerts when accidents are detected.

---

## Features

✅ **REST API Endpoints**
- `/predict` - Accident detection from sensor data
- `/health` - Service health monitoring
- `/model-info` - Model metadata and configuration

✅ **ML Inference**
- Loads trained CNN model from Phase 1
- Real-time sensor data preprocessing
- Sub-20ms inference time

✅ **Alert System**
- Email notifications via SMTP (Gmail supported)
- SMS notifications via Twilio (optional)
- GPS location in alerts with Google Maps link

✅ **Event Logging**
- All predictions logged to CSV
- Separate accident event log
- Timestamped with GPS coordinates

✅ **Production Ready**
- CORS enabled for mobile apps
- Environment-based configuration
- Comprehensive error handling
- Health check endpoint for monitoring

---

## Architecture

```
┌─────────────────┐
│  Android App    │
│                 │
│  Sensor Data    │
│  (100 samples)  │
└────────┬────────┘
         │ HTTP POST
         │ /predict
         ▼
┌─────────────────┐
│  FastAPI API    │
│                 │
│  - Validate     │
│  - Preprocess   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   ML Service    │
│                 │
│  - Normalize    │
│  - CNN Predict  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Alert Manager  │
│                 │
│  - Email/SMS    │
│  - Event Log    │
└─────────────────┘
```

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your credentials
```

### 3. Start Server
```bash
uvicorn main:app --reload
```

### 4. Test API
```bash
python test_api.py
```

**Detailed instructions**: See [HOW_TO_RUN.md](HOW_TO_RUN.md)

---

## API Documentation

### POST /predict

Predict accident from sensor data window.

**Request Body**:
```json
{
  "sensor_data": [
    {
      "acc_x": 0.12,
      "acc_y": 9.81,
      "acc_z": 0.05,
      "gyro_x": 0.01,
      "gyro_y": 0.02,
      "gyro_z": 0.01
    }
    // ... 99 more (total 100 readings)
  ],
  "gps_location": {
    "latitude": 17.385044,
    "longitude": 78.486671
  },
  "device_id": "device_001"
}
```

**Response**:
```json
{
  "accident_detected": true,
  "probability": 0.9234,
  "confidence": 92.34,
  "threshold": 0.5,
  "timestamp": "2026-01-11T13:45:30.123456",
  "inference_time_ms": 15.67,
  "alert_sent": true,
  "message": "Accident detected! Emergency alerts sent."
}
```

### GET /health

Check service health.

**Response**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2026-01-11T13:45:30.123456"
}
```

### GET /model-info

Get model metadata.

**Response**:
```json
{
  "model_name": "Accident Detection CNN",
  "window_size": 100,
  "num_features": 6,
  "features": ["acc_x", "acc_y", "acc_z", "gyro_x", "gyro_y", "gyro_z"],
  "threshold": 0.5,
  "model_loaded": true,
  "scaler_loaded": true
}
```

---

## Configuration

All configuration via environment variables in `.env` file:

### Server
- `HOST` - Server host (default: 0.0.0.0)
- `PORT` - Server port (default: 8000)

### Model
- `MODEL_PATH` - Path to trained model
- `SCALER_PATH` - Path to scaler
- `DETECTION_THRESHOLD` - Accident threshold (0-1)

### Email Alerts
- `ENABLE_EMAIL_ALERTS` - Enable email (true/false)
- `SMTP_SERVER` - SMTP server address
- `SMTP_PORT` - SMTP port
- `SMTP_USERNAME` - Email username
- `SMTP_PASSWORD` - Email password or app password
- `EMERGENCY_EMAILS` - Comma-separated email list

### SMS Alerts (Optional)
- `ENABLE_SMS_ALERTS` - Enable SMS (true/false)
- `TWILIO_ACCOUNT_SID` - Twilio account SID
- `TWILIO_AUTH_TOKEN` - Twilio auth token
- `TWILIO_PHONE_NUMBER` - Twilio phone number
- `EMERGENCY_PHONES` - Comma-separated phone list

---

## File Structure

```
phase2_backend/
├── main.py              # FastAPI application
├── ml_service.py        # ML inference wrapper
├── models.py            # Pydantic request/response models
├── config.py            # Configuration management
├── alert_manager.py     # Email & SMS alerts
├── event_logger.py      # CSV event logging
├── test_api.py          # API test script
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── .env                 # Your configuration (gitignored)
├── README.md            # This file
└── HOW_TO_RUN.md        # Setup instructions
```

---

## Dependencies

### Core Framework
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation

### ML & Data Processing
- `tensorflow` - Model inference
- `scikit-learn` - Data preprocessing
- `numpy`, `pandas` - Data manipulation

### Alerts & Utilities
- `python-dotenv` - Environment management
- `twilio` - SMS alerts (optional)
- Built-in `smtplib` - Email alerts

---

## Testing

### Interactive API Docs
Open browser: `http://localhost:8000/docs`

### Automated Tests
```bash
python test_api.py
```

Tests include:
- Health check endpoint
- Model info endpoint
- Normal activity prediction (should be negative)
- Accident scenario prediction (should be positive)

### Manual cURL Tests

**Health Check**:
```bash
curl http://localhost:8000/health
```

**Prediction** (requires JSON file):
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d @sample_request.json
```

---

## Logging

### Event Logs
All predictions logged to `logs/`:
- `all_events.csv` - All predictions
- `accidents_detected.csv` - Only accident events

### Log Format
```csv
timestamp,probability,accident_detected,latitude,longitude,device_id,inference_time_ms
2026-01-11T13:45:30,0.9234,True,17.385044,78.486671,device_001,15.67
```

---

## Performance

- **Inference Time**: 5-20ms per prediction
- **Throughput**: ~50-100 requests/second (single instance)
- **Memory Usage**: ~500MB (TensorFlow + model)
- **Model Size**: ~3MB

---

## Integration with Android (Phase 3)

### Endpoint for Android
```
POST http://your-server-ip:8000/predict
```

### Sample Android Request (Retrofit/OkHttp)
```java
// Collect 100 sensor readings
List<SensorReading> sensorData = new ArrayList<>();

// Create request
PredictRequest request = new PredictRequest(
    sensorData,
    new GPSLocation(latitude, longitude),
    "android_device_123"
);

// Make API call
Call<PredictResponse> call = apiService.predict(request);
```

---

## Deployment (Future)

### Docker
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Cloud Hosting
- AWS EC2 / Elastic Beanstalk
- Google Cloud Run
- Azure App Service
- Heroku

---

## Troubleshooting

See [HOW_TO_RUN.md](HOW_TO_RUN.md#troubleshooting) for common issues and solutions.

---

## Next Steps

1. ✅ Test backend locally
2. ✅ Configure email alerts
3. ⏭️ Build Android app (Phase 3)
4. ⏭️ Deploy to cloud
5. ⏭️ Test with real sensor data

---

## License

Educational and research purposes.

**Last Updated**: January 2026  
**Author**: Phase 2 Backend Team
