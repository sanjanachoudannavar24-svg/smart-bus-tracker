import sqlite3

conn = sqlite3.connect("bus.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS stops (
    id INTEGER PRIMARY KEY,
    name TEXT,
    lat REAL,
    lon REAL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_id INTEGER,
    lat REAL,
    lon REAL,
    timestamp TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS crowd_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_id INTEGER,
    stop_id INTEGER,
    passengers INTEGER,
    hour INTEGER,
    day_of_week INTEGER
)
""")

# Sample stops (change these to your real route later)
stops = [
    (1, "Davanagere university", 14.392195, 75.962648),
    (2, "JIT,Bada cross", 14.432130, 75.957570),
    (3, "Bus stand", 14.459885, 75.930323),
    (4, "Railway station", 14.468000, 75.919600),
    (5, "Vidyanagar bus stop", 14.438850, 75.918120),
]
cur.executemany("INSERT OR IGNORE INTO stops VALUES (?,?,?,?)", stops)

conn.commit()
conn.close()
print("Database created!")