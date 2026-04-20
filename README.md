# GhostNet Vortex - Enterprise SOC Platform

## Overview

GhostNet Vortex is an enterprise-grade Security Operations Center (SOC) platform designed for real-time cybersecurity threat detection, deception, and monitoring. Built for Windows environments, it combines machine learning anomaly detection, multi-honeypot deployment, attacker geolocation, threat scoring, and live SOC-style dashboards to provide comprehensive network defense capabilities.

This system transforms your local Windows machine into a fully operational SOC, capable of capturing real attacker behavior, visualizing commands, mapping attack origins, and maintaining continuous threat intelligence.

## Features

### 🔍 Real-Time Threat Detection
- Network traffic sniffing and anomaly detection using ML (Isolation Forest)
- Automated alert generation with severity classification
- Threat scoring engine (0-100 scale) with risk assessment

### 🐚 Multi-Honeypot Deployment
- SSH, Telnet, and FTP honeypots using Cowrie framework
- Docker-based containerized deployment for easy scaling
- Automatic attacker interaction logging

### 🌍 Attacker Geolocation & Mapping
- Real-time IP geolocation using external APIs
- Interactive attack map visualization with Folium
- ISP and location intelligence for threat attribution

### 📊 SOC-Style Dashboard
- Live Streamlit dashboard with auto-refresh (2-second intervals)
- Real-time metrics: alerts, threats, packets, honeypots active
- Threat severity charts, traffic volume graphs, and attack type analysis

### 💻 Command Visualization
- Captures and displays attacker commands in real-time
- Forensic logging of all honeypot interactions
- Command frequency analysis and statistics

### 🔄 Continuous Monitoring
- Background alert streaming and log processing
- System health monitoring and resource tracking
- MongoDB/JSON dual storage for persistence

### 🛡️ Deception Engine
- Dynamic ghost service deployment on threat detection
- Container orchestration with Docker
- Automated response to anomalous traffic

## Requirements

### System Requirements
- **Operating System**: Windows 10/11 (PowerShell 5.1+)
- **RAM**: Minimum 4GB, Recommended 8GB+
- **Disk Space**: 2GB free space
- **Network**: Administrative privileges for packet sniffing

### Software Dependencies
- **Python**: 3.8 or higher
- **Docker Desktop**: Latest version for Windows
- **MongoDB**: Optional (falls back to JSON logs)

### Python Packages
```
streamlit
plotly
pandas
streamlit-autorefresh
pymongo
docker
scikit-learn
joblib
requests
folium
streamlit-folium
scapy
```

## Installation

### 1. Clone or Download
Place the `Ghostnet_vortex/` folder in your desired directory.

### 2. Install Python Dependencies
```powershell
cd C:\Path\To\Ghostnet_vortex
pip install -r requirements.txt
```

### 3. Install Docker Desktop
- Download and install Docker Desktop for Windows
- Ensure Docker daemon is running
- Enable "Expose daemon on tcp://localhost:2375" if needed

### 4. Optional: Install MongoDB
- Download MongoDB Community Server for Windows
- Start MongoDB service or run `mongod` manually
- Default connection: `mongodb://localhost:27017`

## Project Structure

```
Ghostnet_vortex/
├── backend/
│   ├── main_engine.py          # Core threat detection engine
│   ├── status_manager.py       # System status monitoring
│   └── threat_scoring.py       # Threat scoring calculations
├── deception/
│   ├── cowrie/
│   │   ├── log_reader.py       # Cowrie log processing
│   │   └── logs/cowrie.json    # Honeypot interaction logs
│   ├── command_visualizer.py   # Command capture and visualization
│   ├── deploy_ghost.py         # Deception service deployment
│   ├── docker_manager.py       # Docker container management
│   └── honeypots/
│       ├── docker-compose.honeypots.yml  # Multi-honeypot config
│       ├── ssh_honeypot/
│       ├── telnet_honeypot/
│       └── ftp_honeypot/
├── frontend/
│   ├── app.py                  # Main Streamlit dashboard
│   ├── components/
│   │   ├── alerts_table.py     # Alert display components
│   │   ├── charts.py           # Data visualization charts
│   │   ├── deployment_panel.py # Honeypot deployment UI
│   │   ├── header.py           # Dashboard header
│   │   ├── logs_view.py        # Command logs viewer
│   │   ├── map.py              # Attack map visualization
│   │   ├── metrics.py          # Dashboard metrics cards
│   │   └── sidebar.py          # Navigation sidebar
│   └── utils/
│       ├── data_loader.py      # Data loading and processing
│       ├── realtime_updater.py # Auto-refresh utilities
│       └── status_manager.py   # System status utilities
├── network/
│   ├── sniffer.py              # Network packet capture
│   └── traffic_log.json        # Traffic capture logs
├── database/
│   ├── logs/
│   │   ├── alerts.json         # Alert storage
│   │   ├── commands.json       # Command capture storage
│   │   ├── geo_cache.json      # Geolocation cache
│   │   └── network.json        # Network traffic storage
│   ├── mongo_client.py         # MongoDB connection
│   └── schema.py               # Data schema definitions
├── alerts/
│   ├── alert_manager.py        # Alert dispatching
│   ├── alert_stream.py         # Real-time alert streaming
│   ├── email_alert.py          # Email notifications
│   └── telegram_alert.py       # Telegram notifications
├── auth/
│   ├── login.py                # Authentication
│   ├── logout.py
│   ├── roles.py
│   ├── session_manager.py
│   └── users.py
├── api/
│   ├── main.py                 # FastAPI endpoints
│   ├── routes/
│   │   ├── alerts_routes.py
│   │   ├── auth_routes.py
│   │   ├── deception_routes.py
│   │   ├── network_routes.py
│   │   └── system_routes.py
│   └── dependencies.py
├── config/
│   └── config.yaml             # System configuration
├── utils/
│   ├── config_loader.py        # Configuration loading
│   ├── error_handler.py        # Error handling utilities
│   ├── geolocation.py          # IP geolocation service
│   └── logging_config.py       # Logging configuration
├── monitoring/
│   ├── health_monitor.py       # System health checks
│   ├── resource_monitor.py     # Resource usage monitoring
│   └── service_monitor.py      # Service status monitoring
├── system/
│   └── status_manager.py       # Overall system status
├── license/
│   ├── license_manager.py      # License validation
│   ├── license_store.json      # License storage
│   └── license_validator.py    # License checking
├── logs/                       # General logs directory
├── docker-compose.yml          # Main Docker services
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## How to Run

### Quick Start (4-Terminal Setup)

Open **4 separate PowerShell terminals** from the project root directory:

#### Terminal 1: Start Honeypots
```powershell
docker compose -f deception/honeypots/docker-compose.honeypots.yml up -d
```
This launches SSH (2222), Telnet (2223), and FTP (2224) honeypots.

#### Terminal 2: Start Network Sniffer
```powershell
python network/sniffer.py
```
Captures network traffic and detects anomalies.

#### Terminal 3: Start Backend Engine
```powershell
python backend/main_engine.py
```
Processes alerts, manages deception, and coordinates monitoring.

#### Terminal 4: Start Dashboard
```powershell
streamlit run frontend/app.py
```
Launches the SOC dashboard at `http://localhost:8501`

### Alternative: Single Command (Advanced)
For automated startup, create a PowerShell script:

```powershell
# start_soc.ps1
Start-Process powershell -ArgumentList "docker compose -f deception/honeypots/docker-compose.honeypots.yml up -d"
Start-Process powershell -ArgumentList "python network/sniffer.py"
Start-Process powershell -ArgumentList "python backend/main_engine.py"
Start-Process powershell -ArgumentList "streamlit run frontend/app.py"
```

### Stopping the System
```powershell
# Stop honeypots
docker compose -f deception/honeypots/docker-compose.honeypots.yml down

# Kill Python processes
Get-Process python | Stop-Process -Force
Get-Process streamlit | Stop-Process -Force
```

## Usage Guide

### Dashboard Navigation
- **Dashboard Overview**: Real-time metrics and attack map
- **Traffic Capture**: Live network traffic monitoring
- **ML Anomaly Detection**: Model status and predictions
- **Deception Deployment**: Honeypot management
- **Forensic Intelligence**: Alert search and command logs

### Key Metrics Explained
- **Total Alerts**: All detected security events
- **Active Threats**: Threats in last 2 minutes
- **Packets Captured**: Network packets analyzed
- **Honeypots Active**: Running deception services
- **Threat Score**: Overall system risk (0-100)
- **Blocked IPs**: High-severity attacker IPs
- **System Uptime**: Platform operational time

### Alert Severity Levels
- **Low**: Informational events (0-30 threat score)
- **Medium**: Moderate threats (31-70 threat score)
- **High**: Critical security events (71-100 threat score)

### Command Visualization
Captured attacker commands are displayed in the Forensic Intelligence section, showing:
- Timestamp of execution
- Attacker IP address
- Executed command
- Source honeypot

## Configuration

### config/config.yaml
```yaml
alerts:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    username: "your-email@gmail.com"
    password: "your-app-password"
  telegram:
    enabled: false
    bot_token: "your-bot-token"
    chat_id: "your-chat-id"

network:
  interface: "Ethernet"  # Network interface for sniffing
  capture_filter: "tcp port 22 or tcp port 23 or tcp port 21"

deception:
  auto_deploy: true
  max_containers: 10
  container_timeout: 3600
```

## Security Considerations

### ⚠️ Important Warnings
- **Network Sniffing**: Requires administrative privileges
- **Honeypots**: May attract real attackers - monitor closely
- **Docker**: Ensure container security and resource limits
- **Geolocation**: External API calls may expose IP addresses
- **Production Use**: This is a research/demo platform - not for production SOC use

### Best Practices
- Run in isolated network segments
- Monitor system resources during operation
- Regularly update Docker images and Python packages
- Backup logs and configuration files
- Use VPN for remote dashboard access

## Troubleshooting

### Common Issues

**Dashboard not loading**
- Check if Streamlit is installed: `pip list | findstr streamlit`
- Verify port 8501 is available
- Check firewall settings

**Honeypots not starting**
- Ensure Docker Desktop is running
- Check Docker daemon: `docker info`
- Verify ports 2222-2224 are free

**No traffic captured**
- Run PowerShell as Administrator
- Check network interface name in config
- Verify network permissions

**ML model errors**
- Ensure scikit-learn and joblib are installed
- Check for `backend/models/isolation_forest_v1.pkl`

**Geolocation not working**
- Check internet connectivity
- Verify `requests` package installation
- API rate limits may apply

### Logs and Debugging
- Check `logs/` directory for system logs
- View container logs: `docker logs <container_name>`
- Enable debug logging in `config/config.yaml`

## Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make changes following the existing code style
4. Test on Windows environment
5. Submit pull request

### Code Style
- Use type hints for all functions
- Follow PEP 8 Python standards
- Add docstrings to new functions
- Test changes with multiple honeypots active

## License

This project is licensed under the MIT License - see the [LICENSE](license/) file for details.

## Disclaimer

This software is provided for educational and research purposes only. The authors are not responsible for any misuse, damage, or legal consequences resulting from the use of this software. Always ensure compliance with local laws and regulations when deploying cybersecurity tools.

## Support

For issues, questions, or contributions:
- Create an issue on the project repository
- Check the troubleshooting section above
- Review system logs for error details

---

**Built with ❤️ for cybersecurity research and education**