# import json
# import os
# import random
# import time
# from datetime import datetime, timezone
# from pathlib import Path

# from azure.iot.device import IoTHubDeviceClient, Message
# from dotenv import load_dotenv


# def load_config():
#     """
#     Load simulator settings from the JSON config file.
#     This keeps static sensor metadata outside the code.
#     """
#     config_path = Path("config/sensor_config.json")

#     with config_path.open("r", encoding="utf-8") as file:
#         return json.load(file)


# def build_device_env_map():
#     """
#     Map each device ID to the matching environment variable value.
#     We use this so each simulated sensor sends data with its own identity.
#     """
#     return {
#         "sensor-dows-lake": os.getenv("DOWS_LAKE_DEVICE_CONNECTION_STRING"),
#         "sensor-fifth-avenue": os.getenv("FIFTH_AVENUE_DEVICE_CONNECTION_STRING"),
#         "sensor-nac": os.getenv("NAC_DEVICE_CONNECTION_STRING"),
#     }


# def generate_sensor_reading(device_id, location):
#     """
#     Generate one realistic sensor reading.
#     The values are random but kept within believable winter ranges.
#     """
#     return {
#         "deviceId": device_id,
#         "location": location,
#         "timestamp": datetime.now(timezone.utc).isoformat(),
#         "iceThicknessCm": round(random.uniform(24.0, 38.0), 1),
#         "surfaceTemperatureC": round(random.uniform(-8.0, 1.0), 1),
#         "snowAccumulationCm": round(random.uniform(0.0, 6.0), 1),
#         "externalTemperatureC": round(random.uniform(-15.0, 2.0), 1),
#     }


# def create_clients(config):
#     """
#     Create one IoT Hub client per device.
#     Each device uses its own connection string.
#     """
#     device_env_map = build_device_env_map()
#     clients = []

#     for sensor in config["sensors"]:
#         device_id = sensor["deviceId"]
#         connection_string = device_env_map.get(device_id)

#         if not connection_string:
#             raise ValueError(f"Missing connection string for device: {device_id}")

#         client = IoTHubDeviceClient.create_from_connection_string(connection_string)
#         clients.append(
#             {
#                 "deviceId": device_id,
#                 "location": sensor["location"],
#                 "client": client,
#             }
#         )

#     return clients


# def send_one_round(clients):
#     """
#     Send one telemetry message from each device.
#     This is useful both for testing and for the continuous loop.
#     """
#     for device in clients:
#         payload = generate_sensor_reading(device["deviceId"], device["location"])
#         payload_json = json.dumps(payload)

#         message = Message(payload_json)
#         message.content_encoding = "utf-8"
#         message.content_type = "application/json"

#         device["client"].send_message(message)

#         print(f"Sent from {device['deviceId']}: {payload_json}")


# def main():
#     """
#     Main simulator flow:
#     1. Load environment variables
#     2. Load JSON config
#     3. Create device clients
#     4. Send telemetry every N seconds
#     """
#     load_dotenv()

#     config = load_config()
#     send_interval = int(os.getenv("SEND_INTERVAL_SECONDS", config["sendIntervalSeconds"]))

#     clients = create_clients(config)

#     print("Sensor simulator started.")
#     print(f"Sending telemetry every {send_interval} seconds. Press Ctrl+C to stop.")

#     try:
#         while True:
#             send_one_round(clients)
#             time.sleep(send_interval)

#     except KeyboardInterrupt:
#         print("\nSimulator stopped by user.")

#     finally:
#         for device in clients:
#             device["client"].disconnect()


# if __name__ == "__main__":
#     main()

import json
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

# Azure IoT SDK classes:
# - IoTHubDeviceClient: creates a connection for one IoT device
# - Message: wraps our JSON payload before sending
from azure.iot.device import IoTHubDeviceClient, Message

# Loads environment variables from the local .env file
from dotenv import load_dotenv


def load_config():
    """
    Read simulator settings from config/sensor_config.json.

    Why:
    - keeps fixed sensor metadata outside the Python code
    - easier to change device IDs or locations later
    """
    config_path = Path("config/sensor_config.json")

    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_device_env_map():
    """
    Match each device ID to its connection string from .env.

    Why:
    - each simulated sensor must connect using its own device identity
    - IoT Hub uses device-specific connection strings
    """
    return {
        "sensor-dows-lake": os.getenv("DOWS_LAKE_DEVICE_CONNECTION_STRING"),
        "sensor-fifth-avenue": os.getenv("FIFTH_AVENUE_DEVICE_CONNECTION_STRING"),
        "sensor-nac": os.getenv("NAC_DEVICE_CONNECTION_STRING"),
    }


def generate_sensor_reading(device_id, location):
    """
    Create one fake sensor reading.

    The values are random but kept in realistic winter ranges
    for the Rideau Canal scenario.
    """
    return {
        "deviceId": device_id,
        "location": location,

        # UTC timestamp so all Azure services use a consistent time format
        "timestamp": datetime.now(timezone.utc).isoformat(),

        # Random sensor values
        "iceThicknessCm": round(random.uniform(24.0, 38.0), 1),
        "surfaceTemperatureC": round(random.uniform(-8.0, 1.0), 1),
        "snowAccumulationCm": round(random.uniform(0.0, 6.0), 1),
        "externalTemperatureC": round(random.uniform(-15.0, 2.0), 1),
    }


def create_clients(config):
    """
    Create one IoT Hub client per device.

    Output example:
    [
        {
            "deviceId": "sensor-dows-lake",
            "location": "Dow's Lake",
            "client": <IoTHubDeviceClient object>
        },
        ...
    ]
    """
    device_env_map = build_device_env_map()
    clients = []

    for sensor in config["sensors"]:
        device_id = sensor["deviceId"]
        connection_string = device_env_map.get(device_id)

        # Stop early if a connection string is missing
        if not connection_string:
            raise ValueError(f"Missing connection string for device: {device_id}")

        # Create a real Azure IoT Hub client for this device
        client = IoTHubDeviceClient.create_from_connection_string(connection_string)

        # Save useful info together so we can loop through all devices later
        clients.append(
            {
                "deviceId": device_id,
                "location": sensor["location"],
                "client": client,
            }
        )

    return clients


def send_one_round(clients):
    """
    Send one message from each simulated sensor.

    One round means:
    - Dow's Lake sends once
    - Fifth Avenue sends once
    - NAC sends once
    """
    for device in clients:
        # Create one fresh reading for this device
        payload = generate_sensor_reading(device["deviceId"], device["location"])

        # Convert Python dictionary to JSON text
        payload_json = json.dumps(payload)

        # Wrap JSON text in Azure IoT message object
        message = Message(payload_json)

        # Tell IoT Hub what format this message uses
        message.content_encoding = "utf-8"
        message.content_type = "application/json"

        # Send message to Azure IoT Hub
        device["client"].send_message(message)

        # Print to terminal so we can verify data is being sent
        print(f"Sent from {device['deviceId']}: {payload_json}")


def main():
    """
    Main program flow:

    1. Load environment variables from .env
    2. Load sensor config from JSON file
    3. Create one IoT Hub client per device
    4. Send messages forever every N seconds
    """
    # Read local .env values into process.env
    load_dotenv()

    # Read static config like locations and device IDs
    config = load_config()

    # Use SEND_INTERVAL_SECONDS from .env if provided,
    # otherwise fall back to the JSON config value
    send_interval = int(
        os.getenv("SEND_INTERVAL_SECONDS", config["sendIntervalSeconds"])
    )

    # Create Azure IoT Hub connections for all configured sensors
    clients = create_clients(config)

    print("Sensor simulator started.")
    print(f"Sending telemetry every {send_interval} seconds. Press Ctrl+C to stop.")

    try:
        # Infinite loop: keep sending sensor data until user stops program
        while True:
            send_one_round(clients)
            time.sleep(send_interval)

    except KeyboardInterrupt:
        # Runs when user presses Ctrl+C
        print("\nSimulator stopped by user.")

    finally:
        # Always disconnect cleanly from IoT Hub before exiting
        for device in clients:
            device["client"].disconnect()


# Start the program only when this file is run directly
if __name__ == "__main__":
    main()