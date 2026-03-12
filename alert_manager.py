"""
Alert Manager - Phase 2 Backend
Handles emergency notifications via Email and SMS
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Optional Twilio import (only if SMS alerts are enabled)
try:
    from twilio.rest import Client as TwilioClient
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    logger.warning("Twilio not installed. SMS alerts will be disabled.")


class AlertManager:
    """Manages emergency alerts via Email and SMS."""
    
    def __init__(
        self,
        # Email configuration
        enable_email: bool = True,
        smtp_server: str = 'smtp.gmail.com',
        smtp_port: int = 587,
        smtp_username: str = '',
        smtp_password: str = '',
        from_email: str = '',
        emergency_emails: List[str] = None,
        # SMS configuration
        enable_sms: bool = False,
        twilio_account_sid: str = '',
        twilio_auth_token: str = '',
        twilio_phone: str = '',
        emergency_phones: List[str] = None
    ):
        """
        Initialize alert manager.
        
        Args:
            enable_email: Enable email alerts
            smtp_server: SMTP server address
            smtp_port: SMTP server port
            smtp_username: SMTP username
            smtp_password: SMTP password
            from_email: Sender email address
            emergency_emails: List of recipient emails
            enable_sms: Enable SMS alerts
            twilio_account_sid: Twilio account SID
            twilio_auth_token: Twilio auth token
            twilio_phone: Twilio phone number
            emergency_phones: List of recipient phone numbers
        """
        # Email setup
        self.enable_email = enable_email and bool(smtp_username) and bool(smtp_password)
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
        self.from_email = from_email or smtp_username
        self.emergency_emails = emergency_emails or []
        
        # SMS setup
        self.enable_sms = enable_sms and TWILIO_AVAILABLE and bool(twilio_account_sid)
        self.twilio_client = None
        self.twilio_phone = twilio_phone
        self.emergency_phones = emergency_phones or []
        
        if self.enable_sms:
            try:
                self.twilio_client = TwilioClient(twilio_account_sid, twilio_auth_token)
                logger.info("✓ Twilio SMS client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Twilio: {e}")
                self.enable_sms = False
        
        # Log configuration
        logger.info(f"Alert Manager initialized:")
        logger.info(f"  Email alerts: {'Enabled' if self.enable_email else 'Disabled'}")
        logger.info(f"  SMS alerts: {'Enabled' if self.enable_sms else 'Disabled'}")
        logger.info(f"  Email recipients: {len(self.emergency_emails)}")
        logger.info(f"  SMS recipients: {len(self.emergency_phones)}")
    
    def send_accident_alert(
        self,
        probability: float,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        device_id: Optional[str] = None
    ) -> dict:
        """
        Send accident alert via all enabled channels.
        
        Args:
            probability: Accident probability
            latitude: GPS latitude
            longitude: GPS longitude
            device_id: Device identifier
        
        Returns:
            Dictionary with alert status
        """
        results = {
            'email_sent': False,
            'sms_sent': False,
            'errors': []
        }
        
        # Prepare alert message
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        location_str = f"{latitude}, {longitude}" if latitude and longitude else "Unknown"
        google_maps_link = f"https://www.google.com/maps?q={latitude},{longitude}" if latitude and longitude else ""
        
        # Send email alert
        if self.enable_email and self.emergency_emails:
            try:
                self._send_email_alert(
                    probability=probability,
                    timestamp=timestamp,
                    location=location_str,
                    maps_link=google_maps_link,
                    device_id=device_id
                )
                results['email_sent'] = True
                logger.info(f"✓ Email alert sent to {len(self.emergency_emails)} recipients")
            except Exception as e:
                error_msg = f"Failed to send email: {e}"
                results['errors'].append(error_msg)
                logger.error(error_msg)
        
        # Send SMS alert
        if self.enable_sms and self.emergency_phones:
            try:
                self._send_sms_alert(
                    probability=probability,
                    timestamp=timestamp,
                    location=location_str,
                    device_id=device_id
                )
                results['sms_sent'] = True
                logger.info(f"✓ SMS alert sent to {len(self.emergency_phones)} recipients")
            except Exception as e:
                error_msg = f"Failed to send SMS: {e}"
                results['errors'].append(error_msg)
                logger.error(error_msg)
        
        return results
    
    def _send_email_alert(
        self,
        probability: float,
        timestamp: str,
        location: str,
        maps_link: str,
        device_id: Optional[str]
    ):
        """Send email alert to all emergency contacts."""
        subject = "🚨 ACCIDENT DETECTED - Emergency Alert"
        
        # HTML email body
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: #d32f2f;">🚨 ACCIDENT DETECTED</h2>
            <p><strong>An accident has been detected by the smartphone monitoring system.</strong></p>
            
            <table style="border-collapse: collapse; width: 100%; max-width: 500px;">
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Timestamp:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{timestamp}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Confidence:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{probability * 100:.2f}%</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Location:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{location}</td>
                </tr>
                {f'<tr><td style="padding: 8px; border: 1px solid #ddd;"><strong>Device ID:</strong></td><td style="padding: 8px; border: 1px solid #ddd;">{device_id}</td></tr>' if device_id else ''}
            </table>
            
            {f'<p><a href="{maps_link}" style="display: inline-block; margin-top: 20px; padding: 10px 20px; background-color: #1976d2; color: white; text-decoration: none; border-radius: 4px;">View Location on Google Maps</a></p>' if maps_link else ''}
            
            <p style="margin-top: 30px; color: #666; font-size: 12px;">
                This is an automated alert from the Accident Detection System.<br>
                Please check on the individual immediately.
            </p>
        </body>
        </html>
        """
        
        # Create message
        message = MIMEMultipart('alternative')
        message['Subject'] = subject
        message['From'] = self.from_email
        message['To'] = ', '.join(self.emergency_emails)
        
        html_part = MIMEText(html_body, 'html')
        message.attach(html_part)
        
        # Send email
        with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.send_message(message)
    
    def _send_sms_alert(
        self,
        probability: float,
        timestamp: str,
        location: str,
        device_id: Optional[str]
    ):
        """Send SMS alert to all emergency contacts."""
        sms_body = (
            f"🚨 ACCIDENT DETECTED!\n"
            f"Time: {timestamp}\n"
            f"Confidence: {probability * 100:.1f}%\n"
            f"Location: {location}\n"
            f"Please check immediately!"
        )
        
        for phone in self.emergency_phones:
            try:
                self.twilio_client.messages.create(
                    body=sms_body,
                    from_=self.twilio_phone,
                    to=phone
                )
            except Exception as e:
                logger.error(f"Failed to send SMS to {phone}: {e}")


# Singleton instance
_alert_manager_instance = None


def get_alert_manager(
    enable_email: bool = True,
    smtp_server: str = '',
    smtp_port: int = 587,
    smtp_username: str = '',
    smtp_password: str = '',
    from_email: str = '',
    emergency_emails: List[str] = None,
    enable_sms: bool = False,
    twilio_account_sid: str = '',
    twilio_auth_token: str = '',
    twilio_phone: str = '',
    emergency_phones: List[str] = None
) -> AlertManager:
    """Get or create the alert manager singleton instance."""
    global _alert_manager_instance
    
    if _alert_manager_instance is None:
        _alert_manager_instance = AlertManager(
            enable_email=enable_email,
            smtp_server=smtp_server,
            smtp_port=smtp_port,
            smtp_username=smtp_username,
            smtp_password=smtp_password,
            from_email=from_email,
            emergency_emails=emergency_emails,
            enable_sms=enable_sms,
            twilio_account_sid=twilio_account_sid,
            twilio_auth_token=twilio_auth_token,
            twilio_phone=twilio_phone,
            emergency_phones=emergency_phones
        )
    
    return _alert_manager_instance
