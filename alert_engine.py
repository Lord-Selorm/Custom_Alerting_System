import time
from typing import Dict, Any, List, Optional
import operator

class AlertEngine:
    """
    Evaluates metrics against alert rules and triggers notifications
    """
    
    OPERATORS = {
        '>': operator.gt,
        '<': operator.lt,
        '>=': operator.ge,
        '<=': operator.le,
        '==': operator.eq,
        '!=': operator.ne
    }
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.alert_states = {}  # Track alert states
        self.metrics_history = []
        self.max_history = 60  # Store up to 60 minutes of history
        
    def process_metrics(self, metrics_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Process new metrics and return triggered alerts
        """
        timestamp = metrics_data['timestamp']
        metrics = metrics_data['metrics']
        
        # Add to history
        self.metrics_history.append((timestamp, metrics))
        
        # Trim old history
        current_time = time.time()
        self.metrics_history = [
            (ts, m) for ts, m in self.metrics_history 
            if current_time - ts <= self.max_history * 60
        ]
        
        triggered_alerts = []
        
        for alert in self.config.get('alerts', []):
            if self._should_trigger_alert(alert, metrics):
                alert_data = {
                    'alert': alert['name'],
                    'metric': alert['metric'],
                    'value': self._get_metric_value(metrics, alert['metric']),
                    'threshold': alert['threshold'],
                    'condition': alert['condition'],
                    'timestamp': timestamp,
                    'notifications': alert.get('notify', [])
                }
                triggered_alerts.append(alert_data)
                
        return triggered_alerts
    
    def _should_trigger_alert(self, alert: Dict[str, Any], current_metrics: Dict[str, Any]) -> bool:
        """
        Check if an alert condition is met based on historical metrics
        """
        metric_name = alert['metric']
        condition = alert['condition']
        threshold = alert['threshold']
        duration = alert.get('duration', 60)  # Default 60 seconds
        
        # Get current metric value
        current_value = self._get_metric_value(current_metrics, metric_name)
        if current_value is None:
            return False
            
        # Get operator function
        op_func = self.OPERATORS.get(condition)
        if not op_func:
            print(f"Unknown operator: {condition}")
            return False
            
        # Check current condition
        if not op_func(current_value, threshold):
            # Reset alert state if condition is not met
            if alert['name'] in self.alert_states:
                del self.alert_states[alert['name']]
            return False
            
        # Check if alert is in cooldown
        last_alert_time = self.alert_states.get(alert['name'], {}).get('last_alert_time', 0)
        cooldown = self.config.get('settings', {}).get('alert_cooldown', 300)
        
        if time.time() - last_alert_time < cooldown:
            return False
            
        # Check duration condition
        if duration > 0:
            # Check if condition has been true for the required duration
            alert_start = self.alert_states.get(alert['name'], {}).get('alert_start', time.time())
            
            # Check if we have enough history
            if time.time() - alert_start < duration:
                # Update alert state but don't trigger yet
                self.alert_states[alert['name']] = {
                    'alert_start': alert_start,
                    'last_alert_time': 0
                }
                return False
                
        # All conditions met, update state and trigger alert
        self.alert_states[alert['name']] = {
            'alert_start': time.time(),
            'last_alert_time': time.time()
        }
        
        return True
    
    def _get_metric_value(self, metrics: Dict[str, Any], metric_path: str) -> Optional[float]:
        """
        Get a metric value using dot notation (e.g., 'cpu.percent')
        """
        parts = metric_path.split('.')
        value = metrics
        
        try:
            for part in parts:
                value = value[part]
            return float(value) if isinstance(value, (int, float)) else None
        except (KeyError, TypeError, ValueError):
            return None
