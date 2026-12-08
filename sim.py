import sqlite3
import time
import json
from urllib import request

print("Starting simulator...")

conn = sqlite3.connect("bus.db")
stops = conn.execute("SELECT lat, lon FROM stops ORDER BY id").fetchall()
conn.close()
print("Stops found:", len(stops))

STEPS = 20

def send(lat, lon):
    data = json.dumps({"bus_id": 1, "lat": lat, "lon": lon}).encode()
    req = request.Request(
        "http://127.0.0.1:8000/location",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    try:
        request.urlopen(req, timeout=3)
    except Exception as e:
        print("Could not reach server:", e)

if len(stops) < 2:
    print("Need at least 2 stops in the database!")
else:
    while True:
        for i in range(len(stops) - 1):
            lat1, lon1 = stops[i]
            lat2, lon2 = stops[i + 1]
            for s in range(STEPS):
                t = s / STEPS
                lat = lat1 + (lat2 - lat1) * t
                lon = lon1 + (lon2 - lon1) * t
                send(lat, lon)
                print("Bus at", round(lat, 5), round(lon, 5))
                time.sleep(1)