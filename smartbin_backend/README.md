# SmartBin IoT Backend

This is a simple Flask backend for a SmartBin IoT city project.

## Features

- Receives bin telemetry data
- Stores data in SQLite
- Returns latest data for all bins
- Returns history for one bin
- Returns alert bins where fill level is 80% or higher

## Run

```bash
pip install -r requirements.txt
python app.py
```

Backend runs at:

```text
http://localhost:5000
```

## Test with sample data

```bash
curl -X POST http://localhost:5000/api/seed
```

Then open:

```text
http://localhost:5000/api/bins
http://localhost:5000/api/alerts
```

## Send telemetry manually

```bash
curl -X POST http://localhost:5000/api/telemetry \
-H "Content-Type: application/json" \
-d '{"bin_id":"bin_1","fill_level":85,"lat":39.9333,"lng":32.8567,"timestamp":1715600000}'
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/telemetry | Save IoT bin data |
| GET | /api/bins | Get latest data of all bins |
| GET | /api/bins/<bin_id> | Get latest 50 records for one bin |
| GET | /api/alerts | Get bins with fill level >= 80 |
| POST | /api/seed | Create random sample data |