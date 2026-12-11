
import sqlite3

# Create database
conn = sqlite3.connect("agriculture.db")
cursor = conn.cursor()

# Farm records table
cursor.execute("""
CREATE TABLE IF NOT EXISTS farm_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    temperature REAL NOT NULL,
    humidity REAL NOT NULL,
    soil_moisture REAL NOT NULL,
    farm_status TEXT,
    crop_health TEXT,
    irrigation TEXT,
    recommendations TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
""")

# Crop details table
cursor.execute("""
CREATE TABLE IF NOT EXISTS crop_details (
    crop_id INTEGER PRIMARY KEY AUTOINCREMENT,
    crop_name TEXT NOT NULL,
    ideal_temperature TEXT,
    ideal_humidity TEXT,
    ideal_soil_moisture TEXT
)
""")

# Insert sample crop details
cursor.execute("SELECT COUNT(*) FROM crop_details")

if cursor.fetchone()[0] == 0:
    crops = [
        ("Rice", "20-35", "60-80", "40-70"),
        ("Wheat", "15-25", "40-60", "30-50"),
        ("Maize", "18-32", "50-70", "30-60"),
        ("Tomato", "18-30", "50-70", "40-60"),
        ("Cotton", "21-35", "40-70", "30-50")
    ]

    cursor.executemany("""
    INSERT INTO crop_details
    (crop_name, ideal_temperature, ideal_humidity,
     ideal_soil_moisture)
    VALUES (?, ?, ?, ?)
    """, crops)

# Insert sample farm records
cursor.execute("SELECT COUNT(*) FROM farm_records")

if cursor.fetchone()[0] == 0:
    records = [
        (28, 65, 20, "Attention Required",
         "Needs Attention", "Irrigation Recommended",
         "Soil is dry. Irrigation is recommended."),

        (25, 55, 45, "Good",
         "Healthy", "No Immediate Irrigation Required",
         "Farm conditions are within general ranges."),

        (39, 85, 15, "Attention Required",
         "Needs Attention", "Irrigation Recommended",
         "High temperature, humidity and low soil moisture.")
    ]

    cursor.executemany("""
    INSERT INTO farm_records
    (temperature, humidity, soil_moisture,
     farm_status, crop_health, irrigation, recommendations)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, records)

conn.commit()
conn.close()

print("Database created successfully!")
print("Database name: agriculture.db")
print("Tables: farm_records, crop_details")
