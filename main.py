import sys
import psutil
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal


class SystemMonitorThread(QThread):
    """Thread for monitoring system metrics to prevent UI freezing"""
    metrics_updated = pyqtSignal(float, float, float, float)
    error_occurred = pyqtSignal(str)

    def run(self):
        while not self.isInterruptionRequested():
            try:
                cpu = psutil.cpu_percent(interval=0.5)
                ram = psutil.virtual_memory().percent
                disk = psutil.disk_usage('/').percent

                temp = 0
                try:
                    temps = psutil.sensors_temperatures()
                    if temps and 'coretemp' in temps:
                        temp = temps['coretemp'][0].current
                except (AttributeError, KeyError):
                    pass  # Temperature sensor not available

                self.metrics_updated.emit(cpu, ram, disk, temp)

            except Exception as e:
                self.error_occurred.emit(str(e))

    def stop(self):
        self.requestInterruption()
        self.wait()


class SystemWellnessApp(QMainWindow):
    def __init__(self):
        super().__init__()

        try:
            uic.loadUi("systemwellness.ui", self)
        except FileNotFoundError:
            QMessageBox.critical(self, "Error", "UI file not found!")
            sys.exit(1)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load UI: {str(e)}")
            sys.exit(1)

        # Setup UI
        self.setup_ui()

        # Initialize monitoring thread
        self.monitor_thread = SystemMonitorThread()
        self.monitor_thread.metrics_updated.connect(self.update_metrics)
        self.monitor_thread.error_occurred.connect(self.handle_error)

        # Connect signals
        self.startButton.clicked.connect(self.start_monitoring)
        self.stopButton.clicked.connect(self.stop_monitoring)
        self.exitButton.clicked.connect(self.exit_page)

        # Set initial state
        self.stopButton.setEnabled(False)

        # Store previous values for rate of change calculation
        self.previous_cpu = 0
        self.previous_ram = 0
        self.previous_disk = 0
        self.previous_temp = 0
    def exit_page(self):
        self.close()

    def setup_ui(self):

        self.setWindowTitle("System Wellness Monitor")
        self.setStyleSheet("""
            QMainWindow { 
                background-color: #1f2a38; 
            }
            QLabel {
                color: #ffffff;
                font-size: 14px;
            }
            QProgressBar {
                border: 1px solid #3a506b;
                border-radius: 5px;
                text-align: center;
                background-color: #0b132b;
            }
            QProgressBar::chunk {
                background-color: #5bc0be;
                border-radius: 5px;
            }
            QPushButton {
                background-color: #3a506b;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5bc0be;
            }
            QPushButton:disabled {
                background-color: #1c2541;
                color: #6fffe9;
            }
        """)

        # Logo (with fallback)
        try:
            pixmap = QPixmap("/Users/mncedisimotsepe/Downloads/MO-TECH.jpg")
            if not pixmap.isNull():
                self.label.setPixmap(pixmap.scaled(200, 100, Qt.AspectRatioMode.KeepAspectRatio))
                self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            else:
                self.label.setText("MO-TECH Logo")
        except:
            self.label.setText("MO-TECH Logo")


            try:
                pixmap = QPixmap("/Users/mncedisimotsepe/Downloads/MO-TECH.jpg")
                if not pixmap.isNull():
                    self.label_9.setPixmap(pixmap.scaled(200, 100, Qt.AspectRatioMode.KeepAspectRatio))
                    self.label_9.setAlignment(Qt.AlignmentFlag.AlignCenter)
                else:
                    self.label_9.setText("MO-TECH Logo")
            except:
                self.label_9.setText("MO-TECH Logo")

    def start_monitoring(self):
        """Start the monitoring thread"""
        try:
            self.monitor_thread.start()
            self.startButton.setEnabled(False)
            self.stopButton.setEnabled(True)
            self.statusLabel.setText("System Status: Monitoring started...")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to start monitoring: {str(e)}")

    def stop_monitoring(self):
        """Stop the monitoring thread"""
        self.monitor_thread.stop()
        self.startButton.setEnabled(True)
        self.stopButton.setEnabled(False)
        self.statusLabel.setText("System Status: Monitoring stopped")

    def classify_system(self, cpu, ram, disk, temp):
        """Classify system health based on metrics"""
        if cpu < 30 and ram < 50 and disk < 60 and temp < 60:
            return ("Healthy", "#4CAF50")  # Green
        elif cpu < 70 and ram < 75 and disk < 85 and temp < 80:
            return ("Mild Stress", "#FF9800")  # Orange
        else:
            return ("High Stress", "#F44336")  # Red

    def update_metrics(self, cpu, ram, disk, temp):
        """Update UI with new metrics"""
        # Update progress bars
        self.cpuBar.setValue(int(cpu))
        self.ramBar.setValue(int(ram))
        self.diskBar.setValue(int(disk))
        self.tempBar.setValue(int(temp))

        # Update text labels if they exist
        if hasattr(self, 'cpuLabel'):
            self.cpuLabel.setText(f"CPU: {cpu:.1f}%")
        if hasattr(self, 'ramLabel'):
            self.ramLabel.setText(f"RAM: {ram:.1f}%")
        if hasattr(self, 'diskLabel'):
            self.diskLabel.setText(f"Disk: {disk:.1f}%")
        if hasattr(self, 'tempLabel'):
            self.tempLabel.setText(f"Temp: {temp:.1f}°C" if temp > 0 else "Temp: N/A")

        # Calculate rates of change
        cpu_change = cpu - self.previous_cpu
        ram_change = ram - self.previous_ram
        disk_change = disk - self.previous_disk
        temp_change = temp - self.previous_temp

        # Store current values for next comparison
        self.previous_cpu = cpu
        self.previous_ram = ram
        self.previous_disk = disk
        self.previous_temp = temp

        # Get classification
        status, color = self.classify_system(cpu, ram, disk, temp)
        self.statusLabel.setText(f"System Status: {status}")
        self.statusLabel.setStyleSheet(f"color: {color}; font-weight: bold;")

        # rate of change in tooltips
        self.cpuBar.setToolTip(f"CPU: {cpu:.1f}% (Δ{cpu_change:+.1f})")
        self.ramBar.setToolTip(f"RAM: {ram:.1f}% (Δ{ram_change:+.1f})")
        self.diskBar.setToolTip(f"Disk: {disk:.1f}% (Δ{disk_change:+.1f})")
        self.tempBar.setToolTip(f"Temp: {temp:.1f}°C" +
                                (f" (Δ{temp_change:+.1f})" if temp > 0 else ""))

    def handle_error(self, error_msg):
        """Handle errors from monitoring thread"""
        QMessageBox.warning(self, "Monitoring Error", error_msg)
        self.stop_monitoring()

    def closeEvent(self, event):
        """Cleanup when closing the application"""
        if self.monitor_thread.isRunning():
            self.monitor_thread.stop()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # application style
    app.setStyle('Fusion')

    window = SystemWellnessApp()
    window.setMinimumSize(800, 600)
    window.show()

    sys.exit(app.exec())