"""
FastAPI Backend - Phase 2
Smartphone-Based Accident Detection System

Main application file with REST API endpoints.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from datetime import datetime
from typing import Dict

# Import application modules
from models import (
    PredictRequest,
    PredictResponse,
    HealthResponse,
    ModelInfoResponse
)
from ml_service import get_ml_service
from alert_manager import get_alert_manager
from event_logger import get_event_logger
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Accident Detection API",
    description="Backend API for smartphone-based accident detection using CNN",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for Android app compatibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services on startup
ml_service = None
alert_manager = None
event_logger = None


@app.on_event("startup")
async def startup_event():
    """Initialize services when the application starts."""
    global ml_service, alert_manager, event_logger
    
    logger.info("=" * 70)
    logger.info("ACCIDENT DETECTION BACKEND - STARTING UP")
    logger.info("=" * 70)
    
    try:
        # Initialize ML service
        logger.info("Loading ML model...")
        ml_service = get_ml_service()
        ml_service.set_threshold(settings.DETECTION_THRESHOLD)
        logger.info("✓ ML service initialized")
        
        # Initialize alert manager
        logger.info("Initializing alert system...")
        alert_manager = get_alert_manager(
            enable_email=settings.ENABLE_EMAIL_ALERTS,
            smtp_server=settings.SMTP_SERVER,
            smtp_port=settings.SMTP_PORT,
            smtp_username=settings.SMTP_USERNAME,
            smtp_password=settings.SMTP_PASSWORD,
            from_email=settings.ALERT_FROM_EMAIL,
            emergency_emails=settings.EMERGENCY_EMAILS,
            enable_sms=settings.ENABLE_SMS_ALERTS,
            twilio_account_sid=settings.TWILIO_ACCOUNT_SID,
            twilio_auth_token=settings.TWILIO_AUTH_TOKEN,
            twilio_phone=settings.TWILIO_PHONE_NUMBER,
            emergency_phones=settings.EMERGENCY_PHONES
        )
        logger.info("✓ Alert manager initialized")
        
        # Initialize event logger
        if settings.ENABLE_EVENT_LOGGING:
            logger.info("Initializing event logger...")
            event_logger = get_event_logger(settings.LOG_DIRECTORY)
            logger.info("✓ Event logger initialized")
        
        logger.info("=" * 70)
        logger.info("✓ BACKEND READY - Listening on http://{}:{}".format(
            settings.HOST, settings.PORT
        ))
        logger.info("=" * 70)
        
    except Exception as e:
        logger.error(f"Failed to initialize backend: {e}")
        raise


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Accident Detection API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "model_info": "/model-info",
            "predict": "/predict"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint to verify the service is running.
    
    Returns:
        Health status and model loading state
    """
    return HealthResponse(
        status="healthy",
        model_loaded=ml_service is not None and ml_service.model is not None,
        timestamp=datetime.now().isoformat()
    )


@app.get("/model-info", response_model=ModelInfoResponse, tags=["Model"])
async def get_model_info():
    """
    Get information about the loaded ML model.
    
    Returns:
        Model metadata including configuration and parameters
    """
    if ml_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML service not initialized"
        )
    
    return ModelInfoResponse(**ml_service.get_model_info())


@app.post("/predict", response_model=PredictResponse, tags=["Prediction"])
async def predict_accident(request: PredictRequest):
    """
    Predict accident probability from sensor data.
    
    This endpoint receives a window of 100 sensor readings and returns
    the accident probability. If an accident is detected (probability > threshold),
    emergency alerts are automatically triggered.
    
    Args:
        request: Prediction request with sensor data and optional GPS location
    
    Returns:
        Prediction result with accident classification and metadata
    """
    try:
        # Convert request to list of dicts for ML service
        sensor_readings = [reading.dict() for reading in request.sensor_data]
        
        # Perform prediction
        logger.info(f"Received prediction request from device: {request.device_id}")
        prediction_result = ml_service.predict_from_list(sensor_readings)
        
        # Extract GPS coordinates
        latitude = request.gps_location.latitude if request.gps_location else None
        longitude = request.gps_location.longitude if request.gps_location else None
        
        # Initialize response variables
        alert_sent = False
        message = "Normal activity detected."
        
        # If accident detected, trigger alerts
        if prediction_result['accident_detected']:
            logger.warning(
                f"⚠️ ACCIDENT DETECTED! Probability: {prediction_result['probability']:.4f}"
            )
            
            # Send alerts
            alert_results = alert_manager.send_accident_alert(
                probability=prediction_result['probability'],
                latitude=latitude,
                longitude=longitude,
                device_id=request.device_id
            )
            
            alert_sent = alert_results['email_sent'] or alert_results['sms_sent']
            
            if alert_sent:
                message = "Accident detected! Emergency alerts sent."
            else:
                message = "Accident detected! Alert system not configured."
                logger.warning("Alerts not sent - no emergency contacts configured")
        
        # Log event
        if event_logger:
            event_logger.log_event(
                prediction_result=prediction_result,
                latitude=latitude,
                longitude=longitude,
                device_id=request.device_id
            )
        
        # Build response
        response = PredictResponse(
            accident_detected=prediction_result['accident_detected'],
            probability=prediction_result['probability'],
            confidence=prediction_result['confidence'],
            threshold=prediction_result['threshold'],
            timestamp=prediction_result['timestamp'],
            inference_time_ms=prediction_result['inference_time_ms'],
            alert_sent=alert_sent,
            message=message
        )
        
        logger.info(f"Prediction completed: accident={response.accident_detected}, prob={response.probability:.4f}")
        
        return response
        
    except ValueError as e:
        logger.error(f"Invalid request data: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during prediction"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for uncaught errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level="info"
    )
