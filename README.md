# SmartBin IoT Backend

SmartBin is a simple IoT and smart-city project for monitoring waste bin fill levels. A Python simulator generates telemetry, publishes it to AWS IoT Core using MQTT, and also sends the same data to a Flask backend so the dashboard can show live updates.

## Architecture

```text
simulator.py -> MQTT -> AWS IoT Core -> Flask API -> Dashboard
```

The simulator publishes telemetry to MQTT topics like:

```text
bins/bin_1/telemetry
bins/bin_2/telemetry
```

For local visualization, the simulator also posts the same JSON payload to:

```text
POST http://localhost:5000/api/telemetry
```

## Features

- Simulates smart waste bins with random fill-level and location data
- Sends telemetry to AWS IoT Core over MQTT
- Uses X.509 certificates and an AWS IoT policy for device authentication
- Provides a Flask REST API for bin data, alerts, and reports
- Includes a real-time dashboard that refreshes automatically every 5 seconds
- Uses in-memory storage for a simple demo setup

## Technologies

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **IoT Protocol:** MQTT
- **Cloud:** AWS IoT Core
- **Authentication:** X.509 certificates

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Create or update `.env` in the backend folder:

```text
ENDPOINT = "your-aws-iot-endpoint.amazonaws.com"
CLIENT_ID = "Ankara_Smart_Bin_01"
PATH_TO_CERTIFICATE = "certs/your-certificate.pem.crt"
PATH_TO_PRIVATE_KEY = "certs/your-private.pem.key"
PATH_TO_AMAZON_ROOT_CA = "certs/AmazonRootCA1.pem"
FLASK_TELEMETRY_URL = "http://localhost:5000/api/telemetry"
```

Start the Flask backend:

```bash
python app.py
```

Open the dashboard:

```text
http://localhost:5000/dashboard
```

Run the IoT simulator in another terminal:

```bash
python simulator.py
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend status and endpoint list |
| POST | `/api/telemetry` | Receives IoT bin telemetry |
| GET | `/api/bins` | Returns all current bin states |
| GET | `/api/bins/<bin_id>` | Returns one bin by device ID |
| GET | `/api/alerts` | Returns bins with fill level >= 80 |
| GET | `/api/report` | Returns summary report data |
| POST | `/api/seed` | Creates sample test data |
| GET | `/dashboard` | Opens the real-time dashboard |

## AWS IoT Policy

The certificate attached to the simulator must be active and must have an AWS IoT policy attached. For this project, the policy needs permission to connect and publish:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iot:Connect",
      "Resource": "arn:aws:iot:eu-north-1:YOUR_ACCOUNT_ID:client/Ankara_Smart_Bin_01"
    },
    {
      "Effect": "Allow",
      "Action": "iot:Publish",
      "Resource": "arn:aws:iot:eu-north-1:YOUR_ACCOUNT_ID:topic/bins/*/telemetry"
    }
  ]
}
```

Replace `YOUR_ACCOUNT_ID` with your AWS account ID.

## Testing

- Run `python app.py` and open `http://localhost:5000/dashboard`.
- Run `python simulator.py`.
- In AWS IoT Core MQTT test client, subscribe to `bins/+/telemetry`.
- Confirm telemetry messages appear in AWS.
- Confirm the dashboard updates automatically without refreshing the browser.
- Check `http://localhost:5000/api/report` for summary data.
- Check `http://localhost:5000/api/alerts` for critical bins.

## Notes

This project intentionally uses in-memory storage to keep the demo simple. Data resets when the Flask server restarts. A future version could add database storage, AWS Lambda forwarding, map visualization, and historical reports.
