
import csv
import sys
from pathlib import Path
from collections import Counter
from datetime import datetime

#Locate the Bluetooth inventory
project_folder = Path(__file__).resolve().parent.parent

input_file = (
    project_folder / "data" / "private" /
    "live_bluetooth_scan.csv"
)

report_file = (
    project_folder / "data" / "private" /
    "bluetooth_analysis_report.txt"
)


def main():
    print("=== Bluetooth Observation Analysis ===")

    if not input_file.exists():
        print("ERROR: Bluetooth inventory file not found.")
        return 1

    #Read the real Bluetooth inventory
    with open(input_file, "r", newline="",
              encoding="utf-8-sig") as file:

        reader = csv.DictReader(file)

        required = {
            "name", "address", "type",
            "last_signal", "strongest_signal",
            "observations"
        }

        if not required.issubset(reader.fieldnames or []):
            print("ERROR: Missing required CSV columns.")
            return 1

        devices = list(reader)

    #Prepare our analysis variables
    type_counts = Counter()
    named_count = 0
    unnamed_count = 0
    total_observations = 0
    signals = []

    #Analyze each Bluetooth inventory record
    for device in devices:
        device_type = device["type"].strip().upper()
        device_name = device["name"].strip()

        type_counts[device_type] += 1

        if device_name:
            named_count += 1
        else:
            unnamed_count += 1

        try:
            observations = int(device["observations"])
            signal = int(device["strongest_signal"])
        except ValueError:
            print("ERROR: Invalid numeric value in inventory.")
            return 1

        total_observations += observations
        signals.append(signal)

    #Display our findings
    print(f"Bluetooth inventory records: {len(devices)}")
    print(f"Total observations: {total_observations}")
    print(f"Named records: {named_count}")
    print(f"Unnamed records: {unnamed_count}")

    print("\nBluetooth Types:")

    for device_type, count in type_counts.items():
        print(f"{device_type}: {count}")

    if signals:
        print(f"\nStrongest recorded RSSI: {max(signals)} dBm")
        print(f"Weakest per-record peak RSSI: {min(signals)} dBm")

    #Generate our summary report
    report_lines = [
        "BLUETOOTH OBSERVATION REPORT",
        "=" * 40,
        f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}",
        "",
        f"Inventory records: {len(devices)}",
        f"Total observations: {total_observations}",
        f"Named records: {named_count}",
        f"Unnamed records: {unnamed_count}",
        "",
        "BLUETOOTH TYPES"
    ]

    for device_type, count in type_counts.items():
        report_lines.append(f"{device_type}: {count}")

    report_lines.extend([
        "",
        "ASSESSMENT NOTES",
        "- Unnamed Bluetooth advertisements are common.",
        "- Bluetooth addresses may be randomized or rotated.",
        "- RSSI does not establish an exact physical distance.",
        "- These observations do not confirm vulnerabilities."
    ])

    #Save our report
    report_file.parent.mkdir(parents=True, exist_ok=True)

    report_file.write_text(
        "\n".join(report_lines) + "\n",
        encoding="utf-8"
    )

    print(f"\nReport saved to: {report_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())