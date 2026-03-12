"""
Pydantic Models for API Request/Response Validation
Phase 2 Backend - Accident Detection System
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime


class SensorReading(BaseModel):
    """Single sensor reading with 6 features."""
    acc_x: float = Field(..., description="Accelerometer X-axis (m/s²)")
    acc_y: float = Field(..., description="Accelerometer Y-axis (m/s²)")
    acc_z: float = Field(..., description="Accelerometer Z-axis (m/s²)")
    gyro_x: float = Field(..., description="Gyroscope X-axis (rad/s)")
    gyro_y: float = Field(..., description="Gyroscope Y-axis (rad/s)")
    gyro_z: float = Field(..., description="Gyroscope Z-axis (rad/s)")

    class Config:
        json_schema_extra = {
            "example": {
                "acc_x": 0.12,
                "acc_y": 9.81,
                "acc_z": 0.05,
                "gyro_x": 0.01,
                "gyro_y": 0.02,
                "gyro_z": 0.01
            }
        }


class GPSLocation(BaseModel):
    """GPS coordinates."""
    latitude: float = Field(..., description="Latitude coordinate")
    longitude: float = Field(..., description="Longitude coordinate")
    
    class Config:
        json_schema_extra = {
            "example": {
                "latitude": 17.385044,
                "longitude": 78.486671
            }
        }


class PredictRequest(BaseModel):
    """Request body for /predict endpoint."""
    sensor_data: List[SensorReading] = Field(
        ..., 
        description="Array of 100 sensor readings",
        min_length=100,
        max_length=100
    )
    gps_location: Optional[GPSLocation] = Field(
        None,
        description="Optional GPS coordinates"
    )
    device_id: Optional[str] = Field(
        None,
        description="Optional device identifier"
    )
    
    @validator('sensor_data')
    def validate_sensor_data_length(cls, v):
        if len(v) != 100:
            raise ValueError(f'sensor_data must contain exactly 100 readings, got {len(v)}')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "sensor_data": [
                    {
                        "acc_x": 0.12,
                        "acc_y": 9.81,
                        "acc_z": 0.05,
                        "gyro_x": 0.01,
                        "gyro_y": 0.02,
                        "gyro_z": 0.01
                    }
                    # ... 99 more readings
                ],
                "gps_location": {
                    "latitude": 17.385044,
                    "longitude": 78.486671
                },
                "device_id": "android_device_001"
            }
        }


class PredictResponse(BaseModel):
    """Response from /predict endpoint."""
    accident_detected: bool = Field(..., description="Whether an accident was detected")
    probability: float = Field(..., description="Accident probability (0-1)")
    confidence: float = Field(..., description="Confidence percentage")
    threshold: float = Field(..., description="Detection threshold used")
    timestamp: str = Field(..., description="Prediction timestamp (ISO format)")
    inference_time_ms: float = Field(..., description="Inference time in milliseconds")
    alert_sent: bool = Field(False, description="Whether alert was triggered")
    message: str = Field("", description="Additional information")

    class Config:
        json_schema_extra = {
            "example": {
                "accident_detected": True,
                "probability": 0.9234,
                "confidence": 92.34,
                "threshold": 0.5,
                "timestamp": "2026-01-11T13:45:30.123456",
                "inference_time_ms": 15.67,
                "alert_sent": True,
                "message": "Accident detected! Emergency alerts sent."
            }
        }


class HealthResponse(BaseModel):
    """Response from /health endpoint."""
    status: str = Field(..., description="Service health status")
    model_loaded: bool = Field(..., description="Whether ML model is loaded")
    timestamp: str = Field(..., description="Current server timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "model_loaded": True,
                "timestamp": "2026-01-11T13:45:30.123456"
            }
        }


class ModelInfoResponse(BaseModel):
    """Response from /model-info endpoint."""
    model_name: str
    window_size: int
    num_features: int
    features: List[str]
    threshold: float
    model_loaded: bool
    scaler_loaded: bool

    class Config:
        json_schema_extra = {
            "example": {
                "model_name": "Accident Detection CNN",
                "window_size": 100,
                "num_features": 6,
                "features": ["acc_x", "acc_y", "acc_z", "gyro_x", "gyro_y", "gyro_z"],
                "threshold": 0.5,
                "model_loaded": True,
                "scaler_loaded": True
            }
        }
