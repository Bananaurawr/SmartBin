from flask import Flask, request, jsonify
from flask_cors import CORS
import time
import random

app = Flask(__name__)
CORS(app)

# In-memory storage
# This stores only while the backend is running.
bins_data = {}

# Function to determine bin status based on fill level
def get_status(fill_level):
    if fill_level >= 80:
        return "Full"
    elif fill_level >= 50:
        return "Medium"
    return "Empty"

# Function to validate incoming telemetry data
def validate_telemetry(data):
    required_fields = ["bin_id", "fill_level", "lat", "lng", "timestamp"]

    if not data:
        return False, "Request body must be JSON"

    for field in required_fields:
        if field not in data:
            return False, f"Missing field: {field}"

    try:
        fill_level = int(data["fill_level"])
        lat = float(data["lat"])
        lng = float(data["lng"])
        timestamp = int(data["timestamp"])
    except ValueError:
        return False, "fill_level, lat, lng, and timestamp must be numeric"

    if fill_level < 0 or fill_level > 100:
        return False, "fill_level must be between 0 and 100"

    return True, None

# =========================
# Flask API endpoints
# =========================
@app.route("/")
def home():
    return jsonify({
        "message": "SmartBin IoT Backend is running",
        "architecture": "Simulator -> MQTT -> AWS IoT Core -> AWS Lambda -> Flask Backend -> Dashboard",
        "endpoints": [
            "POST /api/telemetry",
            "GET /api/bins",
            "GET /api/bins/<bin_id>",
            "GET /api/alerts",
            "POST /api/seed"
        ]
    })

# Endpoint to receive telemetry data from AWS Lambda
@app.route("/api/telemetry", methods=["POST"])
def receive_telemetry():
    data = request.get_json()

    is_valid, error = validate_telemetry(data)
    if not is_valid:
        return jsonify({"error": error}), 400

    fill_level = int(data["fill_level"])

    telemetry = {
        "bin_id": str(data["bin_id"]),
        "fill_level": fill_level,
        "lat": float(data["lat"]),
        "lng": float(data["lng"]),
        "timestamp": int(data["timestamp"]),
        "status": get_status(fill_level)
    }

    bins_data[telemetry["bin_id"]] = telemetry

    return jsonify({
        "message": "Telemetry received successfully",
        "data": telemetry
    }), 201

# Endpoint to get all bins
@app.route("/api/bins", methods=["GET"])
def get_all_bins():
    return jsonify(list(bins_data.values()))

# Endpoint to get a single bin by ID
@app.route("/api/bins/<bin_id>", methods=["GET"])
def get_single_bin(bin_id):
    if bin_id not in bins_data:
        return jsonify({"error": "Bin not found"}), 404

    return jsonify(bins_data[bin_id])

# Alert endpoint to get bins that are full (fill_level >= 80)
@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    alerts = [
        bin_data for bin_data in bins_data.values()
        if bin_data["fill_level"] >= 80
    ]

    return jsonify(alerts)

# Endpoint to seed sample data for testing
@app.route("/api/seed", methods=["POST"])
def seed_data():
    for i in range(1, 6):
        fill_level = random.randint(0, 100)

        telemetry = {
            "bin_id": f"bin_{i}",
            "fill_level": fill_level,
            "lat": 39.9333 + random.random() * 0.01,
            "lng": 32.8567 + random.random() * 0.01,
            "timestamp": int(time.time()),
            "status": get_status(fill_level)
        }

        bins_data[telemetry["bin_id"]] = telemetry

    return jsonify({
        "message": "Sample bin data created",
        "data": list(bins_data.values())
    }), 201

# Run the Flask app
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)