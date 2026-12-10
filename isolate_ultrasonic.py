from gpiozero import DistanceSensor
from time import sleep

# Exact BCM GPIO pins for each zone
ZONES = {
    "VL": {"echo": 17, "trigger": 27},
    "VR": {"echo": 24, "trigger": 23},
    "HL": {"echo": 6,  "trigger": 26},
    "HR": {"echo": 20, "trigger": 16},
}

def test_one(name, echo_pin, trig_pin, count=10):
    print(f"\n=== Testing {name} (ECHO={echo_pin}, TRIG={trig_pin}) ===", flush=True)
    sensor = DistanceSensor(echo=echo_pin, trigger=trig_pin, max_distance=4)
    try:
        for i in range(count):
            dist_cm = sensor.distance * 100.0
            print(f"  [{name}] reading {i+1}: {dist_cm:5.1f} cm", flush=True)
            sleep(0.1)
    finally:
        sensor.close()

try:
    for zone_name, pins in ZONES.items():
        test_one(zone_name, pins["echo"], pins["trigger"])
except KeyboardInterrupt:
    print("\nStopped.")
