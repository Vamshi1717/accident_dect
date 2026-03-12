# Phase 2 Backend - Quick Start Guide

## ✅ What Was Built

The Phase 2 backend is **complete** and ready for integration! Here's what was created:

### Core Application Files
- **`main.py`** - FastAPI application with 3 REST endpoints
- **`ml_service.py`** - ML inference service (wraps Phase 1 CNN model)
- **`models.py`** - Pydantic request/response validation models
- **`config.py`** - Environment-based configuration management
- **`alert_manager.py`** - Email & SMS emergency alert system
- **`event_logger.py`** - CSV event logging for monitoring

### Configuration & Testing
- **`requirements.txt`** - All Python dependencies
- **`.env.example`** - Configuration template
- **`.env`** - Ready-to-use config (alerts disabled for testing)
- **`test_api.py`** - Comprehensive API test suite

### Documentation
- **`README.md`** - Complete backend documentation
- **`HOW_TO_RUN.md`** - Step-by-step setup instructions

---

## 🚀 How to Run

### Step 1: Install Dependencies

Since you already have phase1_ml_model dependencies, you just need the FastAPI-specific packages:

```powershell
cd phase2_backend
pip install -r requirements.txt
```

**Note**: You already have `fastapi`, `uvicorn`, `pydantic` installed. The remaining dependencies (TensorFlow, scikit-learn) should be installed from Phase 1.

### Step 2: Start the Backend

```powershell
uvicorn main:app --reload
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
✓ Event logger initialized
======================================================================
✓ BACKEND READY - Listening on http://0.0.0.0:8000
======================================================================
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Test the API

In a **new terminal** (keep server running):

```powershell
cd phase2_backend
python test_api.py
```

You should see all 4 tests pass!

---

##  API Endpoints

### 1. Interactive Documentation
Open in browser: **http://localhost:8000/docs**

Try the API directly from the Swagger UI!

### 2. Health Check
```powershell
curl http://localhost:8000/health
```

### 3. Model Info
```powershell
curl http://localhost:8000/model-info
```

### 4. Prediction Endpoint
```powershell
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d @sample.json
```

---

## 📧 Configuring Email Alerts (Optional)

To enable real email alerts when accidents are detected:

1. **Edit `.env` file**:
   ```env
   ENABLE_EMAIL_ALERTS=true
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_app_password
   EMERGENCY_EMAILS=contact1@email.com,contact2@email.com
   ```

2. **For Gmail**: 
   - Go to Google Account → Security → 2-Step Verification
   - Generate "App Password" for Mail
   - Use the 16-character password in `.env`

3. **Restart backend** to load new config

---

## 📊 Event Logs

All predictions are automatically logged to:
- `logs/all_events.csv` - All predictions
- `logs/accidents_detected.csv` - Only detected accidents

View these files to see system activity!

---

## 🔧 Troubleshooting

### "Module not found" errors
```powershell
pip install tensorflow scikit-learn twilio
```

### "Model file not found"
Make sure Phase 1 model is trained:
```powershell
cd ../phase1_ml_model
python train.py
cd ../phase2_backend
```

### Port 8000 already in use
```powershell
uvicorn main:app --reload --port 8001
```

---

## ✅ Verification Checklist

- [ ] Backend starts without errors
- [ ] Can access http://localhost:8000/docs
- [ ] All 4 tests pass in `test_api.py`
- [ ] Model loads correctly (check startup logs)
- [ ] Event logs are created in `logs/` directory
- [ ] (Optional) Email alerts configured and working

---

## 📱 Next Steps - Phase 3

The backend is **ready for Android integration**!

Android app needs to:
1. Collect sensor data (100 samples)
2. Send POST request to `/predict` endpoint
3. Handle response (accident detected or normal)
4. Show alerts to user

**API Endpoint**: `http://your-server-ip:8000/predict`

---

## 📚 Full Documentation

- **Quick Start**: This file
- **Detailed Setup**: [HOW_TO_RUN.md](HOW_TO_RUN.md)
- **API Reference**: [README.md](README.md)
- **Interactive Docs**: http://localhost:8000/docs (when server is running)

---

**Status**: Phase 2 Complete ✅  
**Next**: Android Application (Phase 3)
