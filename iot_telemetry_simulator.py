
import csv
import json
import random
import time
import uuid
import argparse

from datetime import datetime, timezone
from pathlib import Path


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CONTAINERS_FILE = BASE_DIR / "data" / "containers.csv"
SHIPMENTS_FILE = BASE_DIR / "data" / "shipments.csv"
OUTPUT_FILE = BASE_DIR / "data" / "telemetry_events.jsonl"


# ==========================================
# 2. LOAD CSV DATA
# ==========================================

def load_csv(file_path):
    """Load CSV data safely."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    with open(
        file_path,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        return list(csv.DictReader(file))


# ==========================================
# 3. PREPARE VALID CONTAINER-SHIPMENT MAPPING
# ==========================================

def prepare_data(containers, shipments):
    """Keep only containers having valid shipments."""

    shipments_by_container = {}

    for shipment in shipments:

        container_id = shipment.get("container_id")

        if not container_id:
            continue

        shipments_by_container.setdefault(
            container_id, []
        ).append(shipment)

    eligible_containers = [
        container
        for container in containers
        if container["container_id"] in shipments_by_container
    ]

    skipped = len(containers) - len(eligible_containers)

    if not eligible_containers:
        raise ValueError(
            "No valid container-shipment combinations found."
        )

    return eligible_containers, shipments_by_container, skipped


# ==========================================
# 4. GENERATE IOT TELEMETRY
# ==========================================

def generate_telemetry(
    eligible_containers,
    shipments_by_container
):
    """Generate one simulated IoT event."""

    container = random.choice(eligible_containers)

    container_id = container["container_id"]

    shipment = random.choice(
        shipments_by_container[container_id]
    )

    minimum = float(container["temperature_limit_min"])
    maximum = float(container["temperature_limit_max"])

    # Generate normal or abnormal temperature
    if random.random() < 0.10:

        temperature = random.choice([
            maximum + random.uniform(1, 5),
            minimum - random.uniform(1, 5)
        ])

    else:

        temperature = random.uniform(
            minimum, maximum
        )

    humidity = random.uniform(40, 95)

    # Simplified simulated location
    location = random.choice([
        shipment["source_location"],
        shipment["destination_location"]
    ])

    # Determine sensor status
    if temperature < minimum or temperature > maximum:

        sensor_status = "TEMPERATURE_ALERT"

    else:

        sensor_status = "NORMAL"

    event = {

        "event_id": str(uuid.uuid4()),

        "container_id": container_id,

        "shipment_id": shipment["shipment_id"],

        "reading_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "temperature_c": round(temperature, 2),

        "humidity_percent": round(humidity, 2),

        "location": location,

        "sensor_status": sensor_status

    }

    return event


# ==========================================
# 5. RUN SIMULATOR
# ==========================================

def main():

    parser = argparse.ArgumentParser(
        description="AtmoSync IoT Telemetry Simulator"
    )

    parser.add_argument(
        "--events",
        type=int,
        default=5,
        help="Number of telemetry events"
    )

    parser.add_argument(
        "--interval-seconds",
        type=float,
        default=1,
        help="Delay between events"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for reproducible tests"
    )

    args = parser.parse_args()

    if args.events <= 0:
        parser.error("--events must be greater than zero")

    if args.interval_seconds < 0:
        parser.error("--interval-seconds cannot be negative")

    if args.seed is not None:
        random.seed(args.seed)

    print("\n================================")
    print("AtmoSync IoT Simulator Started")
    print("================================\n")

    # Load datasets
    containers = load_csv(CONTAINERS_FILE)
    shipments = load_csv(SHIPMENTS_FILE)

    # Prepare valid combinations
    (
        eligible_containers,
        shipments_by_container,
        skipped
    ) = prepare_data(containers, shipments)

    print(f"Containers loaded: {len(containers)}")
    print(f"Shipments loaded: {len(shipments)}")
    print(f"Eligible containers: {len(eligible_containers)}")
    print(f"Containers skipped: {skipped}")
    print(f"Events requested: {args.events}")

    print(f"\nOutput file: {OUTPUT_FILE}\n")

    normal_count = 0
    alert_count = 0

    # Append events to JSONL
    with open(
        OUTPUT_FILE,
        "a",
        encoding="utf-8"
    ) as output:

        for number in range(args.events):

            event = generate_telemetry(
                eligible_containers,
                shipments_by_container
            )

            output.write(
                json.dumps(event) + "\n"
            )

            output.flush()

            if event["sensor_status"] == "NORMAL":

                normal_count += 1

            else:

                alert_count += 1

            print(
                f"Event {number + 1}/{args.events}: "
                f"{event['container_id']} | "
                f"{event['temperature_c']}°C | "
                f"{event['sensor_status']}"
            )

            if number < args.events - 1:
                time.sleep(args.interval_seconds)

    # Final summary
    print("\n================================")
    print("SIMULATION SUMMARY")
    print("================================")

    print(f"Total events: {args.events}")
    print(f"Normal events: {normal_count}")
    print(f"Temperature alerts: {alert_count}")

    print("\nSimulation completed successfully!")


# ==========================================
# 6. ENTRY POINT
# ==========================================

if __name__ == "__main__":

    try:

        main()

    except (FileNotFoundError, ValueError, KeyError) as error:

        print(f"\nERROR: {error}")

        raise SystemExit(1)
