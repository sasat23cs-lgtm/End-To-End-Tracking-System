"""
Simulates IoT sensor devices (temperature, humidity, gas leakage,
pressure, motion) posting readings to the running Flask API. Useful
for demoing the live monitoring dashboards and alert engine without
real hardware.

Usage (from the project root, with the Flask app already running and
seed.py already executed):

    python sensors/simulator.py --warehouse-id 1 --interval 5

Requires a valid access token - the script logs in as the seeded
'warehouse1' demo account (password ChangeMe@123) unless overridden.
"""
import argparse
import random
import time
import requests

BASE_URL = "http://localhost:5000/api"


def login(username, password):
    resp = requests.post(f"{BASE_URL}/auth/login", json={"username": username, "password": password})
    resp.raise_for_status()
    return resp.json()["access_token"]


def random_reading(sensor_type):
    ranges = {
        "temperature": (-5, 40),      # occasionally breaches the 2-30C safe band
        "humidity": (30, 80),         # occasionally breaches 65% max
        "gas_leakage": (0, 80),       # occasionally breaches 50 ppm threshold
        "pressure": (90, 110),        # occasionally breaches 95-105 kPa band
        "motion": (0, 1),             # 0 = no motion, 1 = motion detected
    }
    low, high = ranges[sensor_type]
    value = random.uniform(low, high)
    return round(value, 2)


def main():
    parser = argparse.ArgumentParser(description="Simulate sensor devices for the Chemical Tracker.")
    parser.add_argument("--warehouse-id", type=int, default=1)
    parser.add_argument("--shipment-id", type=int, default=None)
    parser.add_argument("--interval", type=float, default=5.0, help="seconds between readings")
    parser.add_argument("--username", default="warehouse1")
    parser.add_argument("--password", default="ChangeMe@123")
    parser.add_argument("--iterations", type=int, default=0, help="0 = run forever")
    args = parser.parse_args()

    token = login(args.username, args.password)
    headers = {"Authorization": f"Bearer {token}"}

    sensor_types = ["temperature", "humidity", "gas_leakage", "pressure", "motion"]
    units = {"temperature": "C", "humidity": "%", "gas_leakage": "ppm", "pressure": "kPa", "motion": "bool"}

    count = 0
    print("Starting sensor simulator - press Ctrl+C to stop.")
    while True:
        for sensor_type in sensor_types:
            payload = {
                "sensor_type": sensor_type,
                "value": random_reading(sensor_type),
                "unit": units[sensor_type],
                "warehouse_id": args.warehouse_id,
                "shipment_id": args.shipment_id,
            }
            try:
                resp = requests.post(f"{BASE_URL}/sensors", json=payload, headers=headers, timeout=5)
                data = resp.json()
                alert = data.get("alert_triggered")
                status = f"ALERT: {alert['title']}" if alert else "OK"
                print(f"[{sensor_type}] value={payload['value']}{units[sensor_type]} -> {status}")
            except requests.RequestException as e:
                print(f"Failed to post {sensor_type} reading: {e}")

        count += 1
        if args.iterations and count >= args.iterations:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
