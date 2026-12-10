from gpiozero import DistanceSensor
from time import sleep

# Replace these BCM GPIO numbers with the exact pins wired for each zone:
# VL = Front Left, VR = Front Right, HL = Rear Left, HR = Rear Right
sensors = {
    "VL": DistanceSensor(echo=17, trigger=27, max_distance=4),
    "VR": DistanceSensor(echo=24, trigger=23,  max_distance=4),
    "HL": DistanceSensor(echo=6,  trigger=26,  max_distance=4),
    "HR": DistanceSensor(echo=20, trigger=16, max_distance=4),
}

print("Starting sequential test for VL, VR, HL, and HR (max_distance=4m)...")

try:
    while True:
        readings_cm = {}
        for zone, sensor in sensors.items():
            # sensor.distance returns meters (0.0 to max_distance)
            readings_cm[zone] = sensor.distance * 100.0
            # Wait between triggers so echo waves settle and avoid crosstalk
            sleep(0.05)

        print(
            f"VL: {readings_cm['VL']:5.1f} cm | "
            f"VR: {readings_cm['VR']:5.1f} cm | "
            f"HL: {readings_cm['HL']:5.1f} cm | "
            f"HR: {readings_cm['HR']:5.1f} cm"
        )
        sleep(0.2)

except KeyboardInterrupt:
    print("\nStopped sensor test.")
finally:
    for sensor in sensors.values():
        sensor.close()
