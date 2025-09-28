# Custom Alerting System

A configurable alerting system that monitors system metrics and sends notifications when defined thresholds are exceeded.

## Features

- **Metrics Collection**: Collects CPU, memory, and disk usage metrics
- **Configurable Alerts**: Define alert rules with conditions and thresholds
- **Multiple Notification Channels**: Supports console and email notifications
- **Flexible Configuration**: YAML-based configuration for easy setup
- **Scheduled Monitoring**: Runs checks at configurable intervals

## Prerequisites

- Python 3.7+
- Required packages listed in `requirements.txt`

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd alerting-system
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Copy the example environment file and update with your settings:
   ```bash
   cp .env.example .env
   ```
   Edit the `.env` file with your email configuration.

## Configuration

Edit the `config.yaml` file to customize the monitoring behavior:

```yaml
# Global settings
settings:
  check_interval: 60  # seconds between checks
  alert_cooldown: 300  # seconds between repeated alerts

# Metrics to collect
metrics:
  cpu_percent:
    enabled: true
  memory_percent:
    enabled: true
  disk_usage:
    enabled: true
    path: "C:\\"  # Disk to monitor

# Alert rules
alerts:
  - name: "High CPU Usage"
    metric: "cpu_percent.percent"
    condition: ">"
    threshold: 80
    duration: 300  # seconds
    notify:
      - type: "console"
      - type: "email"
        to: "admin@example.com"
        subject: "High CPU Alert"
```

## Usage

Run the alerting system:

```bash
python main.py
```

The system will run in the foreground and log to both the console and `alerting_system.log`.

## Adding Custom Metrics

To add custom metrics:

1. Extend the `MetricsCollector` class with new metric collection methods
2. Update the configuration file to include the new metrics
3. Add corresponding alert rules as needed

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
