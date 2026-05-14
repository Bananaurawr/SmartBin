import time
import random
import json

from awscrt import mqtt
from awsiot import mqtt_connection_builder


# =========================
# AWS IoT Core settings
# =========================

ENDPOINT = "YOUR_AWS_IOT_ENDPOINT"
CLIENT_ID = "smartbin-simulator"

PATH_TO_CERTIFICATE = "certs/certificate.pem.crt"
PATH_TO_PRIVATE_KEY = "certs/private.pem.key"
PATH_TO_AMAZON_ROOT_CA = "certs/AmazonRootCA1.pem"


# =========================
# MQTT connection
# =========================

mqtt_connection = mqtt_connection_builder.mtls_from_path(
    endpoint=ENDPOINT,
    cert_filepath=PATH_TO_CERTIFICATE,
    pri_key_filepath=PATH_TO_PRIVATE_KEY,
    ca_filepath=PATH_TO_AMAZON_ROOT_CA,
    client_id=CLIENT_ID,
    clean_session=False,
    keep_alive_secs=30
)

print("Connecting to AWS IoT Core...")
connect_future = mqtt_connection.connect()
connect_future.result()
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

            print(f"Sending to {topic}: {data}")

        time.sleep(5)

except KeyboardInterrupt:
    print("Stopping simulator...")

    disconnect_future = mqtt_connection.disconnect()
    disconnect_future.result()

    print("Disconnected.")