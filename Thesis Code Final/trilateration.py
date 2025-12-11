# multi_radar_tracker.py – Python 3-Radar Serial Reader + Trilateration with duplicate filtering

import serial
import re
import time
import numpy as np
from collections import deque
from datetime import datetime

# --- Config ---
radar_ports = {
    "R1": "COM9",
    "R2": "COM10",
    "R3": "COM11",
}

radar_positions = {
    "R1": np.array([0.5, 0.8, 2.0]),   # ceiling
    "R2": np.array([1.0, 0.0, 1.2]),   # ceiling opposite corner
    "R3": np.array([1.0, 0.7, 0.0]),   # floor middle
}

FALL_THRESHOLD = 0.45  # z < 0.45m is a fall

# --- Serial Init ---
pattern = re.compile(r"\[(R\d)\]\s+Range:\s+(\d+)\s+mm,\s+Angle:\s+(-?\d+).*?Frame:\s+(\d+)")
serials = {
    rid: serial.Serial(port, 115200, timeout=1)
    for rid, port in radar_ports.items()
}

last_readings = {rid: (None, None) for rid in radar_ports}  # (range, angle)
history = deque(maxlen=5)
LOG_FILE = "trilateration_log.txt"
open(LOG_FILE, 'w').write("timestamp\tx\ty\tz\tfall\n")

# --- Trilateration ---
def residuals(pos, anchors, ranges):
    return [np.linalg.norm(pos - anchors[i]) - ranges[i] for i in range(3)]

def trilaterate(anchors, ranges):
    from scipy.optimize import least_squares
    guess = np.mean(anchors, axis=0)
    result = least_squares(residuals, guess, args=(anchors, ranges))
    return result.x

print("\n📡 Starting radar tracking. Move around to generate data.\n")

# --- Main Loop ---
try:
    while True:
        readings = {}
        skip_frame = False

        for rid, ser in serials.items():
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            match = pattern.search(line)
            if match:
                range_mm = int(match.group(2))
                angle_deg = int(match.group(3))

                last_range, last_angle = last_readings[rid]
                if last_range == range_mm and last_angle == angle_deg:
                    skip_frame = True
                    break  # skip entire frame if any radar is stuck
                else:
                    last_readings[rid] = (range_mm, angle_deg)

                if 200 <= range_mm <= 3000:
                    r_m = range_mm / 1000.0
                    a_rad = np.radians(angle_deg)
                    x = np.cos(a_rad) * r_m
                    y = np.sin(a_rad) * r_m
                    z = 0
                    readings[rid] = np.array([x, y, z]) + radar_positions[rid]

        if skip_frame or len(readings) < 3:
            print("Waiting for full radar sync or movement...")
            time.sleep(0.2)
            continue

        anchors = [radar_positions[r] for r in ['R1', 'R2', 'R3']]
        dists = [np.linalg.norm(readings[r] - radar_positions[r]) for r in ['R1', 'R2', 'R3']]
        pos = trilaterate(anchors, dists)

        history.append(pos)
        smoothed = np.mean(history, axis=0)
        fall = smoothed[2] < FALL_THRESHOLD

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, 'a') as f:
            f.write(f"{timestamp}\t{smoothed[0]:.2f}\t{smoothed[1]:.2f}\t{smoothed[2]:.2f}\t{fall}\n")

        print(f"✅ New frame at {timestamp} → x: {smoothed[0]:.2f}, y: {smoothed[1]:.2f}, z: {smoothed[2]:.2f} | Fall: {fall}")
        time.sleep(0.2)

except KeyboardInterrupt:
    print("\n⛔ Tracking stopped by user.")
    for s in serials.values():
        s.close()
