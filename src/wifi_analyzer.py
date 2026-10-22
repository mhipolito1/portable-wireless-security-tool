

import csv
from pathlib import Path

#Locate the new CSV file created in the data folder
project_folder = Path(__file__).resolve().parent.parent
csv_file = project_folder / "data" / "sample_wifi_scan.csv"

# Track the number of networks using each security type
security_counts = {
    "WPA3": 0,
    "WPA2": 0,
    "Open": 0,
    "WEP": 0,
    "Other": 0
}
print("=== Wireless Security Analysis ===")

#Open the CSV file and read its information
with open(csv_file, mode="r", newline="", encoding="utf-8") as file:
    networks =csv.DictReader(file)

    for network in networks:
        ssid = network["ssid"]
        security = network["security"]
        signal = network["signal"]

        print(f"\nNetwork: {ssid}")
        print(f"Security: {security}")
        print(f"Signal: {signal} dBm")

        #Count each security type
        if security in security_counts:
            security_counts[security] += 1
        else:
            security_counts["Other"] += 1

        if security == "Open":
            print("WARNING: Open network detected!")
        elif security == "WEP":
            print("WARNING: Outdated WEP encryption detected!")
        elif security in ["WPA2", "WPA3"]:
            print("Encrypted network advertised.")
        else:
            print("NOTICE: Unknown security configuration.")

#Calculate assessment results
total_networks = sum(security_counts.values())

flagged_networks = (
    security_counts["Open"] + security_counts["WEP"]
)

#Display summary
print("\n=== Security Assessment Summary ===")
print(f"Total networks scanned: {total_networks}")

for security, count in security_counts.items():
    print(f"{security}: {count}")

print(f"Networks requiring review: {flagged_networks}")