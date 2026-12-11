
from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

DATABASE = "agriculture.db"


# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_db()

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
    conn.close()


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

    # Overall condition
    if not alerts and moisture_status == "Normal":
        farm_status = "Good"
    else:
        farm_status = "Attention Required"

    # Estimated crop health
    if (
        temp_status == "Normal"
        and humidity_status == "Normal"
        and moisture_status == "Normal"
    ):
        crop_health = "Healthy"

    elif (
        temp_status == "High"
        or temp_status == "Low"
        or moisture_status == "High"
        or moisture_status == "Low"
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

        if not all(map(
            lambda x: x == x and abs(x) != float("inf"),
            [temperature, humidity, moisture]
        )):
            return jsonify({"error": "Invalid numeric values."}), 400

        if not -10 <= temperature <= 60:
            return jsonify({
                "error": "Temperature must be between -10 and 60 °C."
            }), 400

        if not 0 <= humidity <= 100:
            return jsonify({
                "error": "Humidity must be between 0 and 100%."
            }), 400

        if not 0 <= moisture <= 100:
            return jsonify({
                "error": "Soil moisture must be between 0 and 100%."
            }), 400

        result = analyze_farm(
            temperature, humidity, moisture
        )

        conn = get_db()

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
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        record_id = cursor.lastrowid

        conn.commit()
        conn.close()

        result["id"] = record_id
        result["temperature"] = temperature
        result["humidity"] = humidity
        result["soil_moisture"] = moisture

        return jsonify(result)

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Please enter all three valid farm readings."
        }), 400

    except Exception:
        app.logger.exception("Farm analysis failed")
        return jsonify({
            "error": "Unable to analyze farm. Please try again."
        }), 500


# ---------------- DATABASE HISTORY API ----------------

@app.route("/api/history", methods=["GET"])
def history():

    conn = get_db()

    rows = conn.execute("""
        SELECT * FROM farm_records
        ORDER BY id DESC
        LIMIT 20
    """).fetchall()

    conn.close()

    records = [dict(row) for row in rows]

    return jsonify(records)


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    initialize_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
if __name__ == "__main__":
    initialize_database()
    app.run(...)

# ---------------- START APPLICATION ----------------

# Initialize database when Render/Gunicorn starts
initialize_database()

# Run application locally
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
