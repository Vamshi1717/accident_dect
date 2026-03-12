"""
Event Logger - Phase 2 Backend
Logs all prediction events to CSV files for monitoring and analysis
"""

import os
import csv
from datetime import datetime
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class EventLogger:
    """Logs prediction events to CSV files."""
    
    def __init__(self, log_directory: str = './logs'):
        """
        Initialize event logger.
        
        Args:
            log_directory: Directory to store log files
        """
        self.log_directory = log_directory
        self.enabled = True
        
        # Create log directory if it doesn't exist
        os.makedirs(log_directory, exist_ok=True)
        
        # Define log files
        self.all_events_file = os.path.join(log_directory, 'all_events.csv')
        self.accidents_file = os.path.join(log_directory, 'accidents_detected.csv')
        
        # Initialize CSV files with headers if they don't exist
        self._initialize_csv_files()
    
    def _initialize_csv_files(self):
        """Create CSV files with headers if they don't exist."""
        headers = [
            'timestamp',
            'probability',
            'accident_detected',
            'latitude',
            'longitude',
            'device_id',
            'inference_time_ms'
        ]
        
        for filepath in [self.all_events_file, self.accidents_file]:
            if not os.path.exists(filepath):
                with open(filepath, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)
                logger.info(f"Created log file: {filepath}")
    
    def log_event(
        self,
        prediction_result: Dict,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        device_id: Optional[str] = None
    ):
        """
        Log a prediction event.
        
        Args:
            prediction_result: Dictionary with prediction results
            latitude: GPS latitude (optional)
            longitude: GPS longitude (optional)
            device_id: Device identifier (optional)
        """
        if not self.enabled:
            return
        
        try:
            event_data = [
                prediction_result.get('timestamp', datetime.now().isoformat()),
                prediction_result.get('probability', 0.0),
                prediction_result.get('accident_detected', False),
                latitude if latitude is not None else '',
                longitude if longitude is not None else '',
                device_id if device_id else '',
                prediction_result.get('inference_time_ms', 0.0)
            ]
            
            # Log to all events file
            with open(self.all_events_file, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(event_data)
            
            # If accident detected, also log to accidents file
            if prediction_result.get('accident_detected', False):
                with open(self.accidents_file, 'a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(event_data)
                logger.warning(f"ACCIDENT LOGGED: {event_data}")
            
        except Exception as e:
            logger.error(f"Failed to log event: {e}")
    
    def disable(self):
        """Disable event logging."""
        self.enabled = False
        logger.info("Event logging disabled")
    
    def enable(self):
        """Enable event logging."""
        self.enabled = True
        logger.info("Event logging enabled")


# Singleton instance
_event_logger_instance = None


def get_event_logger(log_directory: str = './logs') -> EventLogger:
    """Get or create the event logger singleton instance."""
    global _event_logger_instance
    
    if _event_logger_instance is None:
        _event_logger_instance = EventLogger(log_directory)
    
    return _event_logger_instance
