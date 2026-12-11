
from flask import Flask, render_template, request, jsonify
import sqlite3
import math
import os
from datetime import datetime
from contextlib import closing

app = Flask(__name__)

# ---------------- DATABASE CONFIGURATION ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Supports an optional persistent database path on Render
DATABASE = os.environ.get(
    "DATABASE_PATH",
    os.path.join(BASE_DIR, "agriculture.db")
)


# ---------------- DATABASE CONNECTION ----------------

def get_db():
    conn = sqlite3.connect(DATABASE, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- INITIALIZE DATABASE ----------------

def initialize_database():
    try:
        with closing(get_db()) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS farm_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    temperature REAL NOT NULL,
                    humidity REAL NOT NULL,
                    soil_moisture REAL NOT NULL,
                    farm_status TEXT NOT NULL,
                    crop_health TEXT NOT NULL,
                    irrigation TEXT NOT NULL,
                    recommendations TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.commit()

        app.logger.info("Database initialized successfully.")

    except sqlite3.Error:
        app.logger.exception("Database initialization failed.")
        raise


# ---------------- FARM ANALYSIS ----------------

def analyze_farm(temperature, humidity, moisture):

    alerts = []
    recommendations = []

    # Temperature analysis
    if temperature < 10:
        temp_status = "Low"
        alerts.append("Low temperature alert")
        recommendations.append(
            "Protect sensitive crops from cold conditions."
        )

    elif temperature <= 35:
        temp_status = "Normal"

    else:
        temp_status = "High"
        alerts.append("High temperature alert")
        recommendations.append(
            "Provide suitable shade and monitor water stress."
        )

    # Humidity analysis
    if humidity < 30:
        humidity_status = "Low"
        alerts.append("Low humidity alert")
        recommendations.append(
            "Monitor plants for signs of moisture stress."
        )

    elif humidity <= 80:
        humidity_status = "Normal"

    else:
        humidity_status = "High"
        alerts.append("High humidity alert")
        recommendations.append(
            "Improve ventilation and monitor for fungal diseases."
        )

    # Soil moisture analysis
    if moisture < 30:
        moisture_status = "Low"
        irrigation = "Irrigation Recommended"
        recommendations.append(
            "Soil is dry. Provide irrigation according to crop needs."
        )

    elif moisture <= 60:
        moisture_status = "Normal"
        irrigation = "No Immediate Irrigation Required"
        recommendations.append(
            "Soil moisture is within the general target range."
        )

    else:
        moisture_status = "High"
        irrigation = "Reduce Irrigation"
        recommendations.append(
            "Soil is very wet. Reduce watering and check drainage."
        )

    # Overall farm condition
    if not alerts and moisture_status == "Normal":
        farm_status = "Good"
    else:
        farm_status = "Attention Required"

    # Crop health estimation
    if (
        temp_status == "Normal"
        and humidity_status == "Normal"
        and moisture_status == "Normal"
    ):
        crop_health = "Healthy"

    elif (
        temp_status in ("High", "Low")
        or moisture_status in ("High", "Low")
    ):
        crop_health = "Needs Attention"

    else:
        crop_health = "Moderate"

    return {
        "temperature_status": temp_status,
        "humidity_status": humidity_status,
        "moisture_status": moisture_status,
        "farm_status": farm_status,
        "crop_health": crop_health,
        "irrigation": irrigation,
        "alerts": alerts,
        "recommendations": recommendations
    }


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- ANALYZE FARM API ----------------

@app.route("/api/analyze", methods=["POST"])
def analyze():

    try:
        data = request.get_json(silent=True) or {}

        temperature = float(data["temperature"])
        humidity = float(data["humidity"])
        moisture = float(data["moisture"])

        # Validate numeric values
        if not all(map(math.isfinite, [
            temperature, humidity, moisture
        ])):
            return jsonify({
                "error": "Invalid numeric values."
            }), 400

        # Validate temperature
        if not -10 <= temperature <= 60:
            return jsonify({
                "error": "Temperature must be between -10 and 60 °C."
            }), 400

        # Validate humidity
        if not 0 <= humidity <= 100:
            return jsonify({
                "error": "Humidity must be between 0 and 100%."
            }), 400

        # Validate soil moisture
        if not 0 <= moisture <= 100:
            return jsonify({
                "error": "Soil moisture must be between 0 and 100%."
            }), 400

        # Perform farm analysis
        result = analyze_farm(
            temperature,
            humidity,
            moisture
        )

        # Save result to database
        with closing(get_db()) as conn:

            cursor = conn.execute("""
                INSERT INTO farm_records (
                    temperature,
                    humidity,
                    soil_moisture,
                    farm_status,
                    crop_health,
                    irrigation,
                    recommendations,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                temperature,
                humidity,
                moisture,
                result["farm_status"],
                result["crop_health"],
                result["irrigation"],
                " | ".join(result["recommendations"]),
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ))

            record_id = cursor.lastrowid
            conn.commit()

        # Add readings to API response
        result["id"] = record_id
        result["temperature"] = temperature
        result["humidity"] = humidity
        result["soil_moisture"] = moisture

        return jsonify(result), 200

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Please enter all three valid farm readings."
        }), 400

    except sqlite3.Error:
        app.logger.exception("Database error during farm analysis.")
        return jsonify({
            "error": "Database error while saving farm analysis."
        }), 500

    except Exception:
        app.logger.exception("Farm analysis failed.")
        return jsonify({
            "error": "Unable to analyze farm. Please try again."
        }), 500


# ---------------- DATABASE HISTORY API ----------------

@app.route("/api/history", methods=["GET"])
def history():

    try:
        with closing(get_db()) as conn:

            rows = conn.execute("""
                SELECT * FROM farm_records
                ORDER BY id DESC
                LIMIT 20
            """).fetchall()

        records = [dict(row) for row in rows]

        return jsonify(records), 200

    except sqlite3.Error:
        app.logger.exception("Farm history database error.")
        return jsonify({
            "error": "Unable to load farm history."
        }), 500

    except Exception:
        app.logger.exception("Farm history failed.")
        return jsonify({
            "error": "Unable to load history."
        }), 500


# ---------------- DATABASE HEALTH CHECK ----------------

@app.route("/api/health", methods=["GET"])
def health():

    try:
        with closing(get_db()) as conn:
            conn.execute("SELECT 1").fetchone()

        return jsonify({
            "status": "online",
            "database": "connected"
        }), 200

    except sqlite3.Error:
        app.logger.exception("Health check failed.")
        return jsonify({
            "status": "error",
            "database": "disconnected"
        }), 500


# ---------------- START APPLICATION ----------------

# Runs when Flask is imported by Gunicorn on Render
initialize_database()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )

