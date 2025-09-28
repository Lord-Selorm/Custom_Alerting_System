import yaml
import time
import schedule
import logging
from typing import Dict, Any
from pathlib import Path
from metrics_collector import MetricsCollector
from alert_engine import AlertEngine
from notifier import Notifier
import os
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('alerting_system.log')
    ]
)
logger = logging.getLogger(__name__)

class AlertingSystem:
    """
    Main class for the Alerting System that coordinates between components
    """
    
    def __init__(self, config_path: str = 'config.yaml'):
        """Initialize the alerting system with configuration"""
        self.config = self._load_config(config_path)
        self.metrics_collector = MetricsCollector(self.config)
        self.alert_engine = AlertEngine(self.config)
        self.notifier = Notifier(self.config)
        self.running = False
        
    @staticmethod
    def _load_config(config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Error loading config file: {e}")
            raise
    
    def collect_and_analyze(self):
        """Collect metrics and check for alerts"""
        try:
            # Collect metrics
            metrics_data = self.metrics_collector.collect_metrics()
            
            # Check for alerts
            triggered_alerts = self.alert_engine.process_metrics(metrics_data)
            
            # Send notifications for triggered alerts
            for alert in triggered_alerts:
                logger.info(f"Alert triggered: {alert['alert']}")
                results = self.notifier.send_notifications(alert)
                for notification_type, status in results.items():
                    logger.info(f"Notification {notification_type} status: {status}")
                    
        except Exception as e:
            logger.error(f"Error in collect_and_analyze: {e}", exc_info=True)
    
    def run(self):
        """Run the alerting system on a schedule"""
        if self.running:
            logger.warning("Alerting system is already running")
            return
            
        self.running = True
        
        # Get check interval from config or use default (60 seconds)
        check_interval = self.config.get('settings', {}).get('check_interval', 60)
        
        logger.info(f"Starting alerting system with {check_interval}s check interval")
        
        # Schedule the job
        schedule.every(check_interval).seconds.do(self.collect_and_analyze)
        
        # Initial run
        self.collect_and_analyze()
        
        # Main loop
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down alerting system...")
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)
        finally:
            self.running = False
    
    def stop(self):
        """Stop the alerting system"""
        self.running = False
        logger.info("Alerting system stopped")

def main():
    """Main entry point"""
    # Load environment variables
    load_dotenv()
    
    # Create data directory if it doesn't exist
    Path('data').mkdir(exist_ok=True)
    
    # Initialize and run the alerting system
    try:
        alerting_system = AlertingSystem()
        alerting_system.run()
    except Exception as e:
        logger.critical(f"Failed to start alerting system: {e}", exc_info=True)
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
