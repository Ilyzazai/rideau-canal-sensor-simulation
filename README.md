# Rideau Canal Sensor Simulation

## 1. Overview

This repository contains the IoT sensor simulator for the CST8916 Final Project: Real-time Monitoring System for Rideau Canal Skateway.

The simulator generates and sends real-time telemetry data every 10 seconds for three locations:

- Dow’s Lake
- Fifth Avenue
- NAC

Each simulated device sends JSON messages to Azure IoT Hub, which are later processed by Azure Stream Analytics and stored in downstream services.

### Technologies Used

- Python
- Azure IoT Device SDK (`azure-iot-device`)
- dotenv (`python-dotenv`)
- JSON configuration

### Repository Purpose in Overall Project

This repository is responsible for the data ingestion layer:

`Sensor Simulator → Azure IoT Hub → Stream Analytics → Cosmos DB + Blob Storage`

It simulates real-world IoT devices and provides continuous data for the rest of the system.

---

## 2. Prerequisites

- Python 3 installed
- Virtual environment (`.venv`)
- Azure IoT Hub created
- Three IoT devices registered:
  - `sensor-dows-lake`
  - `sensor-fifth-avenue`
  - `sensor-nac`
- Device connection strings from Azure IoT Hub

---

## 3. Installation

Clone the repository and install dependencies:

```bash
pip install -r requirements.txt
```

### Dependencies used:

- `azure-iot-device`
- `python-dotenv`

---

## 4. Configuration

### Environment Variables

Create a local `.env` file (not committed to GitHub):

```env
DOWS_LAKE_DEVICE_CONNECTION_STRING=...
FIFTH_AVENUE_DEVICE_CONNECTION_STRING=...
NAC_DEVICE_CONNECTION_STRING=...
SEND_INTERVAL_SECONDS=10
```

### Sensor Configuration File

**File:** `config/sensor_config.json`

Defines:

- send interval
- sensor devices
- location names

---

## 5. Usage

Run the simulator:

```bash
python3 sensor_simulator.py
```

### Expected behavior:

- Simulator starts
- Sends telemetry every 10 seconds
- Outputs messages in terminal
- Data is sent to Azure IoT Hub

Stop the simulator:

```bash
Ctrl + C
```

---

## 6. Code Structure

### Project Structure

```text
rideau-canal-sensor-simulation/
├── README.md
├── sensor_simulator.py
├── requirements.txt
├── .env.example
├── .gitignore
└── config/
    └── sensor_config.json
```

### Main File

`sensor_simulator.py`

### Key responsibilities:

- Load configuration (`load_config`)
- Load environment variables (`load_dotenv`)
- Map devices to connection strings (`build_device_env_map`)
- Generate sensor readings (`generate_sensor_reading`)
- Create IoT Hub clients (`create_clients`)
- Send telemetry (`send_one_round`)
- Run continuous loop (`main`)

### Important Functions

- `load_config()` → reads JSON config file
- `build_device_env_map()` → maps device IDs to connection strings
- `generate_sensor_reading()` → creates realistic sensor data
- `create_clients()` → creates IoT Hub device clients
- `send_one_round()` → sends one message per device
- `main()` → controls execution loop

---

## 7. Sensor Data Format

### JSON Structure

Each message contains:

- `deviceId` (string)
- `location` (string)
- `timestamp` (string, ISO format)
- `iceThicknessCm` (number)
- `surfaceTemperatureC` (number)
- `snowAccumulationCm` (number)
- `externalTemperatureC` (number)

### Example Output

```json
{
  "deviceId": "sensor-dows-lake",
  "location": "Dow's Lake",
  "timestamp": "2026-04-15T22:48:31.987267+00:00",
  "iceThicknessCm": 26.0,
  "surfaceTemperatureC": -7.0,
  "snowAccumulationCm": 4.6,
  "externalTemperatureC": -11.5
}
```

---

## 8. Azure IoT Hub Connection

The simulator connects to Azure IoT Hub using:

- Device-specific connection strings
- `IoTHubDeviceClient` (Azure SDK)

Each simulated sensor acts as an independent IoT device.

---

## 9. Troubleshooting

### 1. ModuleNotFoundError: No module named 'azure.iot'

**Cause:** dependencies not installed

**Fix:**

```bash
pip install -r requirements.txt
```

### 2. JSONDecodeError when starting simulator

**Cause:** `sensor_config.json` is empty or invalid

**Fix:** ensure valid JSON format in config file

### 3. Missing connection string error

**Cause:** `.env` not configured correctly

**Fix:** ensure all three device connection strings exist

### 4. No data in Azure IoT Hub

**Cause:** simulator not running or connection issue

**Fix:**

- run simulator
- verify connection strings
- check IoT Hub metrics

---

## Notes

- Data is sent every 10 seconds
- Three locations are simulated:
  - Dow’s Lake
  - Fifth Avenue
  - NAC
- This repository is part of the CST8916 Final Project
- The simulator provides continuous real-time data for the full pipeline


---