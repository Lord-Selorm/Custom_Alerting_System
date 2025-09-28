import psutil
from typing import Dict, Any, Optional
import time

class MetricsCollector:
    """
    Collects system metrics based on configuration
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.metrics_history = {}
        
    def collect_metrics(self) -> Dict[str, Any]:
        """
        Collect all enabled metrics
        """
        metrics = {}
        timestamp = time.time()
        
        if self.config['metrics'].get('cpu_percent', {}).get('enabled', False):
            metrics['cpu_percent'] = self._get_cpu_metrics()
            
        if self.config['metrics'].get('memory_percent', {}).get('enabled', False):
            metrics['memory_percent'] = self._get_memory_metrics()
            
        if self.config['metrics'].get('disk_usage', {}).get('enabled', False):
            path = self.config['metrics']['disk_usage'].get('path', 'C:\\')
            metrics['disk_usage'] = self._get_disk_metrics(path)
            
        return {'timestamp': timestamp, 'metrics': metrics}
    
    def _get_cpu_metrics(self) -> Dict[str, float]:
        """Get CPU usage metrics"""
        return {
            'percent': psutil.cpu_percent(interval=1),
            'cores': psutil.cpu_count(),
            'load_avg': [x / psutil.cpu_count() * 100 for x in psutil.getloadavg()]
        }
    
    def _get_memory_metrics(self) -> Dict[str, float]:
        """Get memory usage metrics"""
        mem = psutil.virtual_memory()
        return {
            'percent': mem.percent,
            'used_gb': mem.used / (1024 ** 3),
            'available_gb': mem.available / (1024 ** 3),
            'total_gb': mem.total / (1024 ** 3)
        }
    
    def _get_disk_metrics(self, path: str) -> Dict[str, float]:
        """Get disk usage metrics for the specified path"""
        try:
            usage = psutil.disk_usage(path)
            return {
                'path': path,
                'percent': usage.percent,
                'free_gb': usage.free / (1024 ** 3),
                'used_gb': usage.used / (1024 ** 3),
                'total_gb': usage.total / (1024 ** 3)
            }
        except Exception as e:
            print(f"Error getting disk metrics for {path}: {e}")
            return {'error': str(e)}
