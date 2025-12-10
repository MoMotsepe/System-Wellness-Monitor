# System-Wellness-Monitor

✨ Features

Real-time Monitoring: Live tracking of CPU, RAM, Disk, and Temperature usage
Smart Classification: Automatically categorizes system health as:

✅ Healthy - Optimal performance
⚠️ Mild Stress - Elevated but manageable
🔥 High Stress - Critical levels
Visual Dashboard: Clean, modern UI with color-coded progress bars
Cross-Platform: Works on Windows, macOS, and Linux
Lightweight: Minimal resource usage while monitoring
📈 Metrics Tracked

CPU Usage: Percentage of processor utilization
RAM Usage: Memory consumption in real-time
Disk Usage: Storage capacity monitoring
Temperature: CPU temperature (when supported)
Rate of Change: Trends showing increasing/decreasing usage
🛠️ Tech Stack

Python 3 - Core programming language
PyQt6 - Modern GUI framework
psutil - Cross-platform system monitoring
Qt Designer - UI design and layout
🚀 Quick Start

bash
# Clone the repository
git clone https://github.com/yourusername/system-wellness-monitor.git

# Install dependencies
pip install PyQt6 psutil

# Run the application
python main.py
🎯 Use Cases

Developers: Monitor system resources during intensive tasks
Gamers: Track performance while gaming
System Admins: Quick health checks for multiple machines
Everyday Users: Keep an eye on system performance
📁 Project Structure

text
system-wellness-monitor/
├── main.py              # Main application logic
├── systemwellness.ui    # Qt Designer UI file
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── assets/             # Icons and images
🔧 Customization

Modify thresholds in classify_system() function
Customize UI colors in Qt Designer
Add additional metrics (network, battery, etc.)
Set custom update intervals
