from collections import Counter
import random
import time

from flask import Flask, jsonify, render_template_string, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# In-memory storage
# This stores only while the backend is running.
bins_data = {}

def get_status(fill_level):
    if fill_level >= 80:
        return "Full"
    if fill_level >= 50:
        return "Medium"
    return "Empty"

# Check if incoming telemetry data is valid
def validate_telemetry(data):
    required_fields = ["bin_id", "fill_level", "lat", "lng", "timestamp"]

    if not data:
        return False, "Request body must be JSON"

    for field in required_fields:
        if field not in data:
            return False, f"Missing field: {field}"

    try:
        fill_level = int(data["fill_level"])
        float(data["lat"])
        float(data["lng"])
        int(data["timestamp"])
    except ValueError:
        return False, "fill_level, lat, lng, and timestamp must be numeric"

    if fill_level < 0 or fill_level > 100:
        return False, "fill_level must be between 0 and 100"

    return True, None

# Backend API endpoints
@app.route("/")
def home():
    return jsonify({
        "message": "SmartBin IoT Backend is running",
        "architecture": "Simulator -> MQTT -> AWS IoT Core -> Flask Backend -> Dashboard",
        "dashboard": "http://localhost:5000/dashboard",
        "endpoints": [
            "POST /api/telemetry",
            "GET /api/bins",
            "GET /api/bins/<bin_id>",
            "GET /api/alerts",
            "GET /api/report",
            "POST /api/seed"
        ]
    })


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


@app.route("/api/bins", methods=["GET"])
def get_all_bins():
    return jsonify(list(bins_data.values()))


@app.route("/api/bins/<bin_id>", methods=["GET"])
def get_single_bin(bin_id):
    if bin_id not in bins_data:
        return jsonify({"error": "Bin not found"}), 404

    return jsonify(bins_data[bin_id])


@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    alerts = [
        bin_data for bin_data in bins_data.values()
        if bin_data["fill_level"] >= 80
    ]

    return jsonify(alerts)


@app.route("/api/report", methods=["GET"])
def get_report():
    bins = list(bins_data.values())

    if not bins:
        return jsonify({
            "total_devices": 0,
            "average_fill_level": 0,
            "status_counts": {},
            "critical_devices": []
        })

    status_counts = Counter(bin_data["status"] for bin_data in bins)
    average_fill_level = round(
        sum(bin_data["fill_level"] for bin_data in bins) / len(bins),
        2
    )

    return jsonify({
        "total_devices": len(bins),
        "average_fill_level": average_fill_level,
        "status_counts": dict(status_counts),
        "critical_devices": [
            bin_data for bin_data in bins
            if bin_data["fill_level"] >= 80
        ]
    })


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


@app.route("/dashboard", methods=["GET"])
def dashboard():
    # For simplicity, we're using render_template_string here.
    # Render_template_string is a quick way to serve HTML without needing separate template files.
    # In a production app, you would typically use render_template with separate HTML files in a templates/ directory.
    return render_template_string("""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SmartBin Dashboard</title>
  <style>
    :root {
      --bg: #f4f7f6;
      --panel: #ffffff;
      --ink: #17202a;
      --muted: #60707d;
      --line: #dbe4e1;
      --green: #0f8f6f;
      --amber: #c47a12;
      --red: #c4352f;
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      background: var(--bg);
      color: var(--ink);
    }

    header {
      background: #0b5f54;
      color: white;
      padding: 22px 28px;
    }

    h1 { margin: 0 0 6px; font-size: 28px; }
    header p { margin: 0; color: #d7ebe7; }

    main {
      width: min(1120px, calc(100% - 32px));
      margin: 24px auto;
      display: grid;
      gap: 18px;
    }

    .toolbar {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;
    }

    button {
      border: 0;
      background: var(--green);
      color: white;
      padding: 10px 14px;
      border-radius: 6px;
      font-weight: 700;
      cursor: pointer;
    }

    button.secondary { background: #244b5a; }

    .stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
    }

    .card, .table-wrap {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
      box-shadow: 0 1px 2px rgba(23, 32, 42, 0.05);
    }

    .label { color: var(--muted); font-size: 14px; }
    .value { font-size: 32px; font-weight: 800; margin-top: 6px; }

    .bars {
      display: grid;
      gap: 12px;
    }

    .bar-row {
      display: grid;
      grid-template-columns: 90px 1fr 64px;
      gap: 12px;
      align-items: center;
    }

    .track {
      height: 18px;
      background: #edf2f1;
      border-radius: 999px;
      overflow: hidden;
    }

    .fill {
      height: 100%;
      width: 0%;
      background: var(--green);
      transition: width 200ms ease;
    }

    .fill.medium { background: var(--amber); }
    .fill.full { background: var(--red); }

    table {
      width: 100%;
      border-collapse: collapse;
    }

    th, td {
      padding: 12px 10px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      white-space: nowrap;
    }

    th { color: var(--muted); font-size: 13px; }
    tr:last-child td { border-bottom: 0; }

    .status {
      display: inline-block;
      min-width: 72px;
      padding: 5px 8px;
      border-radius: 999px;
      color: white;
      text-align: center;
      font-weight: 700;
      font-size: 12px;
    }

    .status.Empty { background: var(--green); }
    .status.Medium { background: var(--amber); }
    .status.Full { background: var(--red); }

    .empty-state {
      padding: 28px;
      color: var(--muted);
      text-align: center;
    }

    @media (max-width: 720px) {
      header { padding: 18px; }
      h1 { font-size: 23px; }
      main { width: min(100% - 20px, 1120px); margin-top: 14px; }
      .bar-row { grid-template-columns: 72px 1fr 48px; }
      .table-wrap { overflow-x: auto; }
    }
  </style>
</head>
<body>
  <header>
    <h1>SmartBin Dashboard</h1>
    <p>Live smart-city bin telemetry, alerts, and fill-level monitoring</p>
  </header>

  <main>
    <section class="toolbar">
      <div class="label" id="lastUpdated">Waiting for data...</div>
      <div>
        <button onclick="seedData()">Create Sample Data</button>
        <button class="secondary" onclick="refreshDashboard()">Refresh</button>
      </div>
    </section>

    <section class="stats">
      <div class="card">
        <div class="label">Devices</div>
        <div class="value" id="totalDevices">0</div>
      </div>
      <div class="card">
        <div class="label">Average Fill</div>
        <div class="value" id="averageFill">0%</div>
      </div>
      <div class="card">
        <div class="label">Critical Alerts</div>
        <div class="value" id="criticalAlerts">0</div>
      </div>
    </section>

    <section class="card">
      <h2>Fill Levels</h2>
      <div class="bars" id="bars"></div>
    </section>

    <section class="table-wrap">
      <h2>Devices</h2>
      <table>
        <thead>
          <tr>
            <th>Device</th>
            <th>Fill</th>
            <th>Status</th>
            <th>Latitude</th>
            <th>Longitude</th>
            <th>Timestamp</th>
          </tr>
        </thead>
        <tbody id="tableBody"></tbody>
      </table>
      <div class="empty-state" id="emptyState">No bin data yet. Click Create Sample Data or send telemetry to /api/telemetry.</div>
    </section>
  </main>

  <script>
    function fillClass(status) {
      if (status === "Full") return "full";
      if (status === "Medium") return "medium";
      return "";
    }

    function formatTime(timestamp) {
      return new Date(timestamp * 1000).toLocaleString();
    }

    async function seedData() {
      await fetch("/api/seed", { method: "POST" });
      await refreshDashboard();
    }

    async function refreshDashboard() {
      const [binsResponse, reportResponse] = await Promise.all([
        fetch("/api/bins"),
        fetch("/api/report")
      ]);

      const bins = await binsResponse.json();
      const report = await reportResponse.json();

      document.getElementById("totalDevices").textContent = report.total_devices;
      document.getElementById("averageFill").textContent = `${report.average_fill_level}%`;
      document.getElementById("criticalAlerts").textContent = report.critical_devices.length;
      document.getElementById("lastUpdated").textContent = `Last updated: ${new Date().toLocaleTimeString()}`;

      document.getElementById("emptyState").style.display = bins.length ? "none" : "block";

      document.getElementById("bars").innerHTML = bins.map((bin) => `
        <div class="bar-row">
          <strong>${bin.bin_id}</strong>
          <div class="track"><div class="fill ${fillClass(bin.status)}" style="width: ${bin.fill_level}%"></div></div>
          <span>${bin.fill_level}%</span>
        </div>
      `).join("");

      document.getElementById("tableBody").innerHTML = bins.map((bin) => `
        <tr>
          <td>${bin.bin_id}</td>
          <td>${bin.fill_level}%</td>
          <td><span class="status ${bin.status}">${bin.status}</span></td>
          <td>${bin.lat.toFixed(5)}</td>
          <td>${bin.lng.toFixed(5)}</td>
          <td>${formatTime(bin.timestamp)}</td>
        </tr>
      `).join("");
    }

    refreshDashboard();
    setInterval(refreshDashboard, 5000);
  </script>
</body>
</html>
    """)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
