"""
ML Inference Service - Phase 2 Backend
Smartphone-Based Accident Detection System

This module wraps the trained CNN model for use in the FastAPI backend.
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
import pickle
import os
from datetime import datetime
from typing import Dict, List, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AccidentDetectionService:
    """
    Production-ready ML service for accident detection.
    Loads the trained model and provides inference API.
    """
    
    def __init__(
        self, 
        model_path: str = '../phase1_ml_model/models/accident_detection_cnn.h5',
        scaler_path: str = '../phase1_ml_model/models/scaler.pkl'
    ):
        """
        Initialize the ML service with trained model and scaler.
        
        Args:
            model_path: Path to the trained CNN model (.h5 file)
            scaler_path: Path to the fitted StandardScaler (.pkl file)
        """
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.model = None
        self.scaler = None
        self.threshold = 0.5  # Default detection threshold
        self.window_size = 100  # Expected window size
        self.num_features = 6  # acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z
        
        self._load_model()
        self._load_scaler()
        
    def _load_model(self):
        """Load the trained CNN model."""
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found: {self.model_path}")
            
            logger.info(f"Loading model from: {self.model_path}")
            self.model = keras.models.load_model(self.model_path)
            logger.info("✓ Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def _load_scaler(self):
        """Load the fitted StandardScaler."""
        try:
            if not os.path.exists(self.scaler_path):
                raise FileNotFoundError(f"Scaler file not found: {self.scaler_path}")
            
            logger.info(f"Loading scaler from: {self.scaler_path}")
            with open(self.scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
            logger.info("✓ Scaler loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load scaler: {e}")
            raise
    
    def preprocess_window(self, sensor_data: np.ndarray) -> np.ndarray:
        """
        Preprocess sensor data for model inference.
        
        Args:
            sensor_data: Numpy array of shape (window_size, num_features)
        
        Returns:
            Preprocessed data ready for model input
        """
        # Validate input shape
        if sensor_data.shape != (self.window_size, self.num_features):
            raise ValueError(
                f"Invalid input shape: {sensor_data.shape}. "
                f"Expected: ({self.window_size}, {self.num_features})"
            )
        
        # Normalize using the fitted scaler
        sensor_data_flat = sensor_data.reshape(-1, self.num_features)
        sensor_data_normalized = self.scaler.transform(sensor_data_flat)
        sensor_data_normalized = sensor_data_normalized.reshape(1, self.window_size, self.num_features)
        
        return sensor_data_normalized
    
    def predict(self, sensor_data: np.ndarray) -> Dict:
        """
        Predict accident probability from sensor data.
        
        Args:
            sensor_data: Numpy array of shape (window_size, num_features)
        
        Returns:
            Dictionary containing:
                - accident_detected (bool): Whether an accident was detected
                - probability (float): Accident probability [0-1]
                - confidence (float): Confidence percentage
                - threshold (float): Detection threshold used
                - timestamp (str): Prediction timestamp
        """
        start_time = datetime.now()
        
        # Preprocess
        preprocessed_data = self.preprocess_window(sensor_data)
        
        # Inference
        probability = float(self.model.predict(preprocessed_data, verbose=0)[0][0])
        
        # Classification
        accident_detected = probability > self.threshold
        confidence = probability if accident_detected else (1 - probability)
        
        # Calculate inference time
        inference_time_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        return {
            'accident_detected': accident_detected,
            'probability': round(probability, 4),
            'confidence': round(confidence * 100, 2),
            'threshold': self.threshold,
            'timestamp': datetime.now().isoformat(),
            'inference_time_ms': round(inference_time_ms, 2)
        }
    
    def predict_from_list(self, sensor_readings: List[Dict]) -> Dict:
        """
        Predict from a list of sensor reading dictionaries.
        
        Args:
            sensor_readings: List of dicts with keys:
                ['acc_x', 'acc_y', 'acc_z', 'gyro_x', 'gyro_y', 'gyro_z']
        
        Returns:
            Prediction results dictionary
        """
        # Validate input
        if len(sensor_readings) != self.window_size:
            raise ValueError(
                f"Invalid number of readings: {len(sensor_readings)}. "
                f"Expected: {self.window_size}"
            )
        
        # Convert to numpy array
        try:
            sensor_data = np.array([
                [
                    reading['acc_x'],
                    reading['acc_y'],
                    reading['acc_z'],
                    reading['gyro_x'],
                    reading['gyro_y'],
                    reading['gyro_z']
                ]
                for reading in sensor_readings
            ])
        except KeyError as e:
            raise ValueError(f"Missing required sensor field: {e}")
        
        return self.predict(sensor_data)
    
    def set_threshold(self, threshold: float):
        """
        Update the detection threshold.
        
        Args:
            threshold: New threshold value (0-1)
        """
        if not 0 <= threshold <= 1:
            raise ValueError("Threshold must be between 0 and 1")
        
        self.threshold = threshold
        logger.info(f"Detection threshold updated to: {threshold}")
    
    def get_model_info(self) -> Dict:
        """
        Get model metadata and configuration.
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_name': 'Accident Detection CNN',
            'window_size': self.window_size,
            'num_features': self.num_features,
            'features': ['acc_x', 'acc_y', 'acc_z', 'gyro_x', 'gyro_y', 'gyro_z'],
            'threshold': self.threshold,
            'model_path': self.model_path,
            'scaler_path': self.scaler_path,
            'model_loaded': self.model is not None,
            'scaler_loaded': self.scaler is not None
        }


# Singleton instance for the backend
_ml_service_instance = None


def get_ml_service() -> AccidentDetectionService:
    """
    Get or create the ML service singleton instance.
    This ensures the model is loaded only once.
    """
    global _ml_service_instance
    
    if _ml_service_instance is None:
        _ml_service_instance = AccidentDetectionService()
    
    return _ml_service_instance
