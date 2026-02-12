**🇬🇧 English** | [🇹🇷 Türkçe](README_TR.md)

# Raspberry Pi Smart Energy Assistant

A voice- and gesture-controlled smart home assistant built for Raspberry Pi. It manages household devices (lamp, TV, water pump), monitors soil moisture, provides smart watering, and offers habit-based reminders — all through Turkish voice commands and hand gestures.

## Features

- **Voice Control** — Recognizes Turkish voice commands using OpenAI Whisper (speech-to-text)
- **Hand Gesture Control** — Detects OK (confirm) and open hand (cancel) gestures via camera using MediaPipe
- **Device Control** — Controls lamp, TV, and water pump through GPIO relay modules
- **Soil Moisture Monitoring** — Reads soil moisture via digital, capacitive, or ADS1115 analog sensors
- **Smart Watering** — Automatically waters plants when soil moisture drops below threshold
- **Habit Reminders** — Learns your usage patterns and suggests actions at typical times
- **Text-to-Speech** — Responds in Turkish using Piper or Pico2wave TTS engines
- **Confirmation Flow** — Asks for voice or gesture confirmation before turning off devices
- **Database Logging** — Records all events, sensor readings, and settings in SQLite

## Hardware Requirements

| Component | Connection | Description |
|-----------|-----------|-------------|
| Raspberry Pi (3/4/5) | — | Main controller |
| Relay Module (3-channel) | GPIO 17, 22, 27 | Controls lamp, water pump, TV |
| Soil Moisture Sensor | GPIO 23 / I2C | Digital or analog (with ADS1115) |
| USB Microphone | USB | For voice commands |
| USB Camera | USB (`/dev/video0`) | For hand gesture detection |
| Water Pump | Via relay (GPIO 22) | 5V/12V DC pump |
| Lamp | Via relay (GPIO 17) | Any relay-controlled lamp |
| IR Transmitter (optional) | LIRC | For TV IR control |

### GPIO Pin Map

| Pin (BCM) | Device |
|-----------|--------|
| GPIO 17 | Lamp relay |
| GPIO 22 | Water pump relay |
| GPIO 27 | TV relay |
| GPIO 23 | Soil moisture sensor (digital) |

## Software Requirements

### Python Packages

```
PyQt6
opencv-python
mediapipe
RPi.GPIO
openai-whisper
sounddevice
soundfile
numpy
```

Optional (for ADS1115 analog sensor):
```
adafruit-circuitpython-ads1x15
busio
board
```

### System Tools (Linux)

- `piper` — Turkish text-to-speech engine
- `aplay` — Audio playback
- `pico2wave` — Alternative TTS engine (optional)
- `irsend` — IR remote control via LIRC (optional, for TV IR mode)

## Installation

### 1. Clone the Project

```bash
cd /home/pi
git clone <repository-url> raspi_assistant
cd raspi_assistant
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv --system-site-packages
source venv/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install PyQt6 opencv-python mediapipe RPi.GPIO openai-whisper sounddevice soundfile numpy
```

If using ADS1115 analog soil sensor:
```bash
pip install adafruit-circuitpython-ads1x15
```

### 4. Install Piper TTS

```bash
# Install Piper following https://github.com/rhasspy/piper
# Download the Turkish voice model:
# tr_TR-fahrettin-medium.onnx
# Place it at: /home/pi/piper/tr_TR-fahrettin-medium.onnx
```

### 5. Configure Settings

Edit `config/settings.py` and adjust the following paths and settings to match your setup:

```python
DB_PATH = "/home/pi/raspi_assistant/database/assistant.db"
PIPER_MODEL_PATH = "/home/pi/piper/tr_TR-fahrettin-medium.onnx"
VENV_PYTHON = "/home/pi/raspi_assistant/venv/bin/python3"
WHISPER_SOCKET = "/tmp/whisper_server.sock"
WHISPER_DEVICE_INDEX = 1  # Your microphone device index
```

### 6. Start Whisper Server (Optional, Recommended)

Running the Whisper server separately keeps the model in memory for faster recognition:

```bash
python whisper/whisper_server.py --model base --lang tr
```

### 7. Run the Application

```bash
python main.py
```

## Project Structure

```
raspi_assistant/
├── main.py                          # Application entry point (PyQt6)
├── command_system.py                # Voice command intent parser
├── config/
│   └── settings.py                  # All configurable settings
├── core/
│   ├── adc_reader.py                # ADS1115 ADC reader for analog sensor
│   ├── behavior.py                  # Intent execution logic
│   ├── camera.py                    # Camera capture & gesture routing
│   ├── gpio_control.py             # GPIO relay control
│   ├── hand_detector.py            # Hand gesture detection (MediaPipe)
│   ├── habit_reminder.py           # Usage pattern analysis & reminders
│   ├── microphone.py               # Voice input worker (Whisper)
│   ├── scheduler.py                # Generic task scheduler
│   ├── smart_watering.py           # Automatic watering logic
│   ├── soil_sensor_capacitive.py   # Capacitive soil sensor driver
│   ├── soil_sensor_digital.py      # Digital soil sensor driver
│   └── tts.py                      # Text-to-speech (Piper/Pico)
├── database/
│   ├── db.py                        # SQLite database wrapper
│   ├── schema.sql                   # Database schema
│   └── assistant.db                 # SQLite database file
├── models/
│   ├── hand_landmark.onnx           # Hand landmark ONNX model
│   └── hand_landmarker.task         # MediaPipe hand landmarker
├── ui/
│   ├── main_window.py              # Main application window
│   └── alerts.py                   # Popup dialogs (info, confirm, alert)
├── whisper/
│   ├── whisper_server.py           # Whisper socket server (persistent)
│   ├── whisper_client.py           # Client for whisper server
│   └── whisper_record.py           # Standalone record & transcribe
├── test_lamp.py                     # Lamp relay test
├── test_microphone.py              # Microphone & Whisper test
├── test_soil_sensor.py             # Soil sensor test
├── test_water_motor.py             # Water pump test
└── view_database.py                # CLI database viewer
```

## Configuration

All settings are in `config/settings.py`:

### Voice Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `VOICE_ASSISTANT_ENABLED` | `True` | Enable/disable voice input |
| `VOICE_POLL_INTERVAL_MS` | `6000` | Interval between voice prompts (ms) |

### Whisper Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `WHISPER_MODEL` | `"base"` | Model size: tiny, base, small, medium, large |
| `WHISPER_DURATION_SEC` | `3.0` | Recording duration per command |
| `WHISPER_DEVICE_INDEX` | `1` | Microphone device index |

### TTS Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `TTS_ENABLED` | `True` | Enable/disable text-to-speech |
| `TTS_ENGINE` | `"piper"` | TTS engine: "piper" or "pico" |

### Soil Sensor Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `SOIL_SENSOR_MODE` | `"digital"` | Sensor type: digital, capacitive, ads1115 |
| `SOIL_DRY_THRESHOLD` | `30` | Moisture % below which soil is considered dry |
| `SOIL_AUTO_CHECK_ENABLED` | `True` | Enable periodic soil checks |
| `SOIL_CHECK_INTERVAL_MS` | `300000` | Check interval (5 minutes) |

### TV Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `TV_CONTROL_MODE` | `"relay"` | Control mode: "relay" or "IR" |
| `TV_IR_REMOTE_NAME` | `"samsung_tv"` | LIRC remote name (IR mode only) |

### Habit Reminder Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `HABIT_HISTORY_DAYS` | `7` | Days of history to analyze |
| `HABIT_MIN_OCCURRENCES` | `3` | Minimum events to trigger suggestion |

## Voice Commands

The assistant understands the following Turkish voice commands:

| Command | Action |
|---------|--------|
| "lambayı aç" / "ışığı aç" | Turn on the lamp |
| "lambayı kapat" / "ışığı kapat" | Turn off the lamp |
| "televizyonu aç" / "TV aç" | Turn on the TV |
| "televizyonu kapat" / "TV kapat" | Turn off the TV |
| "suyu aç" / "sulama yap" | Start watering |
| "suyu kapat" / "sulamayı durdur" | Stop watering |
| "toprak nemi" / "nem ölç" | Check soil moisture |
| "evet" / "tamam" | Confirm action |
| "hayır" / "iptal" | Cancel action |

## Hand Gestures

| Gesture | Action |
|---------|--------|
| OK sign (thumb + index circle) | Confirm |
| Open hand (all fingers extended) | Cancel |

## Database

The application uses SQLite with three tables:

- **system_logs** — Timestamps, event types, and messages for all actions
- **sensor_data** — Sensor readings (soil moisture, etc.) with timestamps
- **system_settings** — Key-value store for persistent settings

Use `view_database.py` to inspect the database from the command line:

```bash
python view_database.py
```

## Test Scripts

| Script | Description |
|--------|-------------|
| `test_lamp.py` | Tests lamp relay toggle on/off |
| `test_water_motor.py` | Runs water pump for 5 seconds |
| `test_soil_sensor.py` | Reads soil sensor; supports auto-watering test mode |
| `test_microphone.py` | Tests microphone input and Whisper transcription |

## Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│  Microphone  │───>│ Whisper STT  │───>│ Command Parser  │
└─────────────┘    └──────────────┘    └────────┬────────┘
                                                │
┌─────────────┐    ┌──────────────┐             │
│   Camera     │───>│ Hand Detect  │─────────────┤
└─────────────┘    └──────────────┘             │
                                                v
                                       ┌────────────────┐
                                       │  Main Window   │
                                       │   (PyQt6 UI)   │
                                       └───────┬────────┘
                                               │
                          ┌────────────────────┼────────────────────┐
                          │                    │                    │
                          v                    v                    v
                   ┌─────────────┐    ┌──────────────┐    ┌──────────────┐
                   │ GPIO Control│    │   Database    │    │  TTS Engine  │
                   │ (Lamp/TV/   │    │  (SQLite)    │    │ (Piper/Pico) │
                   │  Pump/Soil) │    └──────────────┘    └──────────────┘
                   └─────────────┘
```

## License

This project is developed for personal/educational use on Raspberry Pi.
