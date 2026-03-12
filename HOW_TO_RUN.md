# How to Run the Backend - Phase 2

## Quick Start Guide

### Step 1: Install Dependencies

Navigate to the backend directory and install required packages:

```powershell
cd phase2_backend
pip install -r requirements.txt
```

**Installation time**: 2-5 minutes (TensorFlow is large)

---

### Step 2: Configure Environment Variables

1. **Copy the example environment file**:
   ```powershell
   copy .env.example .env
   ```

2. **Edit `.env` file** with your settings:
   
   **Required (for email alerts)**:
   ```env
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_app_password
   EMERGENCY_EMAILS=contact1@example.com,contact2@example.com
   ```

   > **For Gmail Users**:
   > 1. Go to Google Account → Security → 2-Step Verification
   > 2. Click "App Passwords"
   > 3. Generate a new app password for "Mail"
   > 4. Use the 16-character password in `.env` file

   **Optional (for SMS alerts)**:
   ```env
   ENABLE_SMS_ALERTS=true
   TWILIO_ACCOUNT_SID=your_twilio_sid
   TWILIO_AUTH_TOKEN=your_twilio_token
   TWILIO_PHONE_NUMBER=+1234567890
   EMERGENCY_PHONES=+919876543210
   ```

---

### Step 3: Verify Phase 1 Model Exists

Make sure you have the trained model from Phase 1:

```
phase1_ml_model/
  └── models/
      ├── accident_detection_cnn.h5  ← Required
      └── scaler.pkl                 ← Required
```

If missing, train the model first:
```powershell
cd ../phase1_ml_model
python train.py
cd ../phase2_backend
```

---

### Step 4: Start the Backend Server

Run the FastAPI server:

```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output**:
```
======================================================================
ACCIDENT DETECTION BACKEND - STARTING UP
======================================================================
Loading ML model...
✓ ML service initialized
Initializing alert system...
✓ Alert manager initialized
Initializing event logger...
✓ Event logger initialized
======================================================================
✓ BACKEND READY - Listening on http://0.0.0.0:8000
======================================================================
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

---

### Step 5: Verify Backend is Running

**Option 1: Open Browser**
- Go to: `http://localhost:8000/docs`
- You should see the FastAPI interactive documentation

**Option 2: Test Health Endpoint**
```powershell
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2026-01-11T13:45:30.123456"
}
```

---

### Step 6: Run Test Suite

In a **new terminal** (keep server running in first terminal):

```powershell
cd phase2_backend
python test_api.py
```

**Expected Output**:
```
======================================================================
ACCIDENT DETECTION API - TEST SUITE
======================================================================
Testing backend at: http://localhost:8000

======================================================================
TEST 1: Health Check Endpoint
======================================================================
✓ Health check passed

======================================================================
TEST 2: Model Info Endpoint
======================================================================
✓ Model info retrieved successfully

======================================================================
TEST 3: Predict - Normal Activity (Walking)
======================================================================
✓ Correctly classified as normal activity

======================================================================
TEST 4: Predict - Accident Scenario
======================================================================
✓ Correctly detected accident
  Probability: 0.9234
  ⚠️ Alert was sent!

======================================================================
TEST SUMMARY
======================================================================
Health Check......................................... ✓ PASS
Model Info.......................................... ✓ PASS
Normal Activity..................................... ✓ PASS
Accident Detection.................................. ✓ PASS

Results: 4/4 tests passed

🎉 All tests passed!
```

---

## API Endpoints

### 1. Health Check
```http
GET /health
```
Returns service health status.

### 2. Model Information
```http
GET /model-info
```
Returns ML model configuration and metadata.

### 3. Accident Prediction
```http
POST /predict
Content-Type: application/json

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
    // ... 99 more readings (total 100)
  ],
  "gps_location": {
    "latitude": 17.385044,
    "longitude": 78.486671
  },
  "device_id": "android_device_001"
}
```

---

## Troubleshooting

### Issue: "Module not found" errors
**Solution**:
```powershell
pip install -r requirements.txt
```

### Issue: "Model file not found"
**Solution**: Train the model first
```powershell
cd ../phase1_ml_model
python train.py
cd ../phase2_backend
```

### Issue: Email alerts not sending
**Possible causes**:
1. Gmail app password not configured correctly
2. 2-Step Verification not enabled on Google account
3. Wrong SMTP credentials in `.env`

**Check**:
- Verify `.env` file has correct email and password
- Test with a simple email first

### Issue: Port 8000 already in use
**Solution**: Use a different port
```powershell
uvicorn main:app --reload --port 8001
```

### Issue: CORS errors from Android app
**Solution**: Add Android app URL to CORS_ORIGINS in `.env`
```env
CORS_ORIGINS=http://localhost:3000,http://192.168.1.100:3000
```

---

## File Structure

After setup, your directory should look like:

```
phase2_backend/
├── main.py              # FastAPI application
├── ml_service.py        # ML inference service
├── models.py            # Request/response models
├── config.py            # Configuration management
├── alert_manager.py     # Email & SMS alerts
├── event_logger.py      # Event logging
├── test_api.py          # Test script
├── requirements.txt     # Dependencies
├── .env                 # Your config (DO NOT COMMIT)
├── .env.example         # Config template
└── logs/                # Event logs (created automatically)
    ├── all_events.csv
    └── accidents_detected.csv
```

---

## Next Steps

1. ✅ **Test all endpoints** using the Swagger UI at `http://localhost:8000/docs`
2. ✅ **Review event logs** in `logs/` directory
3. ✅ **Configure email alerts** and test with accident scenario
4. ⏭️ **Integrate with Android app** (Phase 3)

---

## Summary

**To run the backend**:
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and configure
3. `uvicorn main:app --reload`
4. Test: `python test_api.py`

**Backend is ready when you see**: ✓ BACKEND READY message and all 4 tests pass! 🎉
