

import csv
from pathlib import Path

#Locate the new CSV file created in the data folder
project_folder = Path(__file__).resolve().parent.parent
csv_file = project_folder / "data" / "sample_wifi_scan.csv"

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

        if security == "Open":
            print("WARNING: Open network detected!")
        elif security == "WEP":
            print("WARNING: Outdated WEP encryption detected!")
        elif security in ["WPA2", "WPA3"]:
            print("Encrypted network advertised.")
        else:
            print("NOTICE: Unknown security configuration.")