import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

class Notifier:
    """
    Handles sending notifications through various channels
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.notification_handlers = {
            'console': self._send_console_notification,
            'email': self._send_email_notification
        }
        
    def send_notifications(self, alert_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Send notifications for an alert through all configured channels
        Returns a dictionary of notification types and their status
        """
        results = {}
        
        for notification in alert_data.get('notifications', []):
            notification_type = notification.get('type')
            if not notification_type:
                continue
                
            handler = self.notification_handlers.get(notification_type)
            if not handler:
                print(f"No handler for notification type: {notification_type}")
                continue
                
            try:
                status = handler(alert_data, notification)
                results[notification_type] = status
            except Exception as e:
                print(f"Error sending {notification_type} notification: {e}")
                results[notification_type] = f"Error: {str(e)}"
                
        return results
    
    def _send_console_notification(self, alert_data: Dict[str, Any], 
                                 notification_config: Dict[str, Any]) -> str:
        """Send notification to console (for debugging)"""
        message = f"\n=== ALERT: {alert_data['alert']} ===\n"
        message += f"Metric: {alert_data['metric']} {alert_data['condition']} {alert_data['threshold']}\n"
        message += f"Current value: {alert_data['value']}\n"
        message += f"Time: {alert_data['timestamp']}\n"
        
        print(message)
        return "Sent to console"
    
    def _send_email_notification(self, alert_data: Dict[str, Any], 
                               notification_config: Dict[str, Any]) -> str:
        """Send email notification"""
        if not self.config['notifications']['email']['enabled']:
            return "Email notifications are disabled"
            
        smtp_config = self.config['notifications']['email']
        
        # Get recipient from notification config or use default
        to_email = notification_config.get('to') or os.getenv('ALERT_RECIPIENTS', '').split(',')[0]
        if not to_email:
            return "No recipient email address provided"
            
        subject = notification_config.get('subject', f"Alert: {alert_data['alert']}")
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = smtp_config['from_email']
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Create email body
        body = f"""
        <h2>Alert: {alert_name}</h2>
        <p><strong>Condition:</strong> {metric} {condition} {threshold}</p>
        <p><strong>Current value:</strong> {value}</p>
        <p><strong>Time:</strong> {timestamp}</p>
        <hr>
        <p>This is an automated alert. Please investigate the issue.</p>
        """.format(
            alert_name=alert_data['alert'],
            metric=alert_data['metric'],
            condition=alert_data['condition'],
            threshold=alert_data['threshold'],
            value=alert_data['value'],
            timestamp=alert_data['timestamp']
        )
        
        msg.attach(MIMEText(body, 'html'))
        
        # Connect to SMTP server and send email
        with smtplib.SMTP(smtp_config['smtp_server'], smtp_config['smtp_port']) as server:
            if smtp_config.get('tls', True):
                server.starttls()
                
            # Use environment variables for credentials if available
            smtp_user = os.getenv('SMTP_USER') or smtp_config.get('smtp_user')
            smtp_password = os.getenv('SMTP_PASSWORD') or smtp_config.get('smtp_password')
            
            if smtp_user and smtp_password:
                server.login(smtp_user, smtp_password)
                
            server.send_message(msg)
            
        return f"Email sent to {to_email}"
