"""
Configuration Management - Phase 2 Backend
Loads settings from environment variables
"""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # Server Configuration
    HOST: str = os.getenv('HOST', '0.0.0.0')
    PORT: int = int(os.getenv('PORT', '8000'))
    
    # Model Paths
    MODEL_PATH: str = os.getenv(
        'MODEL_PATH', 
        'models/accident_detection_cnn.h5'
    )
    SCALER_PATH: str = os.getenv(
        'SCALER_PATH',
        'models/scaler.pkl'
    )
    
    # Detection Settings
    DETECTION_THRESHOLD: float = float(os.getenv('DETECTION_THRESHOLD', '0.5'))
    
    # Email Alert Configuration (SMTP)
    ENABLE_EMAIL_ALERTS: bool = os.getenv('ENABLE_EMAIL_ALERTS', 'true').lower() == 'true'
    SMTP_SERVER: str = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT: int = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USERNAME: str = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD: str = os.getenv('SMTP_PASSWORD', '')
    ALERT_FROM_EMAIL: str = os.getenv('ALERT_FROM_EMAIL', '')
    
    # SMS Alert Configuration (Twilio - Optional)
    ENABLE_SMS_ALERTS: bool = os.getenv('ENABLE_SMS_ALERTS', 'false').lower() == 'true'
    TWILIO_ACCOUNT_SID: str = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN: str = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER: str = os.getenv('TWILIO_PHONE_NUMBER', '')
    
    # Emergency Contacts
    EMERGENCY_EMAILS: List[str] = [
        email.strip() 
        for email in os.getenv('EMERGENCY_EMAILS', '').split(',')
        if email.strip()
    ]
    EMERGENCY_PHONES: List[str] = [
        phone.strip()
        for phone in os.getenv('EMERGENCY_PHONES', '').split(',')
        if phone.strip()
    ]
    
    # Logging
    LOG_DIRECTORY: str = os.getenv('LOG_DIRECTORY', './logs')
    ENABLE_EVENT_LOGGING: bool = os.getenv('ENABLE_EVENT_LOGGING', 'true').lower() == 'true'
    
    # CORS Settings
    CORS_ORIGINS: List[str] = [
        origin.strip()
        for origin in os.getenv('CORS_ORIGINS', '*').split(',')
    ]


# Create singleton settings instance
settings = Settings()
