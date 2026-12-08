import math
import sqlite3
from datetime import datetime
from typing import Optional

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI()
model = joblib.load("crowd_model.pkl")

def get_db():
    conn = sqlite3.connect("bus.db")
    conn.row_factory = sqlite3.Row
    return conn

class Location(BaseModel):
    bus_id: int
    lat: float
    lon: float

@app.get("/")
def home():
    return {"message": "Smart Bus Tracker is running"}

@app.get("/stops")
def get_stops():
    conn = get_db()
    rows = conn.execute("SELECT * FROM stops").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/location")
def update_location(loc: Location):
    conn = get_db()
    conn.execute(
        "INSERT INTO locations (bus_id, lat, lon, timestamp) VALUES (?,?,?,?)",
        (loc.bus_id, loc.lat, loc.lon, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()
    return {"status": "saved"}

@app.get("/buses")
def get_buses():
    conn = get_db()
    rows = conn.execute("""
        SELECT l.* FROM locations l
        JOIN (SELECT bus_id, MAX(id) AS max_id
              FROM locations GROUP BY bus_id) m
        ON l.id = m.max_id
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.get("/map")
def map_page():
    return FileResponse("index.html")

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))

def dist_to_segment(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

@app.get("/eta/{bus_id}")
def get_eta(bus_id: int):
    conn = get_db()
    bus = conn.execute(
        "SELECT * FROM locations WHERE bus_id=? ORDER BY id DESC LIMIT 1",
        (bus_id,),
    ).fetchone()
    stops = conn.execute("SELECT * FROM stops ORDER BY id").fetchall()
    conn.close()

    if bus is None:
        return {"error": "bus not found"}

    best_i, best_d = 0, float("inf")
    for i in range(len(stops) - 1):
        d = dist_to_segment(
            bus["lat"], bus["lon"],
            stops[i]["lat"], stops[i]["lon"],
            stops[i + 1]["lat"], stops[i + 1]["lon"],
        )
        if d < best_d:
            best_d, best_i = d, i

    nxt = stops[best_i + 1]
    dist_m = haversine(bus["lat"], bus["lon"], nxt["lat"], nxt["lon"])
    speed_mps = 20 * 1000 / 3600  # assumed average speed: 20 km/h
    eta_min = dist_m / speed_mps / 60

    return {
        "bus_id": bus_id,
        "stop_id": nxt["id"],
        "next_stop": nxt["name"],
        "distance_m": round(dist_m),
        "eta_minutes": round(eta_min, 1),
    }

@app.get("/predict")
def predict(stop_id: int, hour: Optional[int] = None, day: Optional[int] = None):
    now = datetime.now()
    if hour is None:
        hour = now.hour
    if day is None:
        day = now.weekday()
    X = pd.DataFrame(
        [[hour, day, stop_id]], columns=["hour", "day_of_week", "stop_id"]
    )
    level = model.predict(X)[0]
    return {"stop_id": stop_id, "hour": hour, "day": day, "crowd_level": level}