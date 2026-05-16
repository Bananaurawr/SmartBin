import json
import os
import random
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from awscrt import mqtt
from awsiot import mqtt_connection_builder

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"


def load_env_file(path):
    if not path.exists():
        return

    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip().lstrip("\ufeff")
        value = value.strip().strip('"').strip("'")
        if not os.environ.get(key):
            os.environ[key] = value


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing {name}. Add it to .env or set it as an environment variable.")
    return value


def resolve_project_path(path_value):
    path = Path(path_value)
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


def normalize_endpoint(value):
    return value.replace("https://", "").replace("http://", "").strip("/ ").lower()


load_env_file(ENV_FILE)

# =========================
# AWS IoT Core settings
# =========================
ENDPOINT = normalize_endpoint(required_env("ENDPOINT"))
CLIENT_ID = required_env("CLIENT_ID")
PATH_TO_CERTIFICATE = resolve_project_path(required_env("PATH_TO_CERTIFICATE"))
PATH_TO_PRIVATE_KEY = resolve_project_path(required_env("PATH_TO_PRIVATE_KEY"))
PATH_TO_AMAZON_ROOT_CA = resolve_project_path(required_env("PATH_TO_AMAZON_ROOT_CA"))
FLASK_TELEMETRY_URL = os.getenv("FLASK_TELEMETRY_URL", "http://localhost:5000/api/telemetry")

for cert_path in [PATH_TO_CERTIFICATE, PATH_TO_PRIVATE_KEY, PATH_TO_AMAZON_ROOT_CA]:
    if not cert_path.exists():
        raise FileNotFoundError(f"Certificate file not found: {cert_path}")

# =========================
# MQTT connection
# =========================
mqtt_connection = mqtt_connection_builder.mtls_from_path(
    endpoint=ENDPOINT,
    cert_filepath=str(PATH_TO_CERTIFICATE),
    pri_key_filepath=str(PATH_TO_PRIVATE_KEY),
    ca_filepath=str(PATH_TO_AMAZON_ROOT_CA),
    client_id=CLIENT_ID,
    clean_session=False,
    keep_alive_secs=30
)

print("Connecting to AWS IoT Core...")
try:
    connect_future = mqtt_connection.connect()
    connect_future.result()
except Exception as error:
    print("Could not connect to AWS IoT Core.")
    print("Check that the certificate is active and has an IoT policy attached.")
    print("Also confirm the policy allows iot:Connect and iot:Publish for this client/topic.")
    raise error
print("Connected!")


# =========================
# Generate smart bin data
# =========================
def generate_data(bin_id):
    return {
        "bin_id": bin_id,
        "fill_level": random.randint(0, 100),
        "lat": 39.9333 + (random.random() * 0.01),
        "lng": 32.8567 + (random.random() * 0.01),
        "timestamp": int(time.time())
    }


# =========================
# Send data to Flask backend
# =========================
def send_to_backend(data):
    payload = json.dumps(data).encode("utf-8")
    request = Request(
        FLASK_TELEMETRY_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urlopen(request, timeout=3) as response:
            if response.status not in (200, 201):
                print(f"Backend returned HTTP {response.status}")
    except URLError as error:
        print(f"Could not send data to Flask backend: {error}")
# =========================
# Publish data
# =========================
try:
    while True:
        for i in range(1, 6):
            data = generate_data(f"bin_{i}")
            topic = f"bins/{data['bin_id']}/telemetry"

            mqtt_connection.publish(
                topic=topic,
                payload=json.dumps(data),
                qos=mqtt.QoS.AT_LEAST_ONCE
            )

            send_to_backend(data)

            print(f"Sending to {topic}: {data}")

        time.sleep(5)

except KeyboardInterrupt:
    print("Stopping simulator...")

    disconnect_future = mqtt_connection.disconnect()
    disconnect_future.result()

    print("Disconnected.")






