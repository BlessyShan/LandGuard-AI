# LANDGUARD AI Prototype

SIH26010 MVP:
Field survey -> boundary points -> digital parcel -> record matching -> change detection -> verification report.

## Run
PowerShell:
cd "D:\LANDGUARD AI"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py

Open http://127.0.0.1:5000

Second terminal:
python hardware_simulator.py

## Hardware
Arduino libraries:
TinyGPSPlus, Adafruit GFX Library, Adafruit SSD1306.
Optional full sensor version also needs Adafruit MPU6050, Adafruit Unified Sensor, Adafruit VL53L0X.

Basic wiring:
GPS TX -> ESP32 GPIO16
GPS RX -> ESP32 GPIO17
OLED SDA -> GPIO21
OLED SCL -> GPIO22
MARK button -> GPIO4 and GND

Edit WIFI_SSID, WIFI_PASSWORD and SERVER_URL in the .ino file.
Use the laptop LAN IP in SERVER_URL, not 127.0.0.1.

Important: NEO-6M is normal GNSS, not RTK. Do not claim centimeter accuracy.
The OpenCV module is a baseline change detector; trained YOLO/U-Net can be added later.
LANDGUARD flags discrepancies and never decides legal ownership.
