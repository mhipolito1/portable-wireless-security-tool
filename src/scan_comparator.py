

import csv
from pathlib import Path

#Locate the data folder
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "data"

#Read a wireless scan from a CSV file
def load_scan(filename):
    file_path = data_folder / filename

    with open(file_path, mode="r", newline="",
              encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


#Load the baseline and current scan
baseline = load_scan("baseline_wifi_scan.csv")
current = load_scan("current_wifi_scan.csv")

print("=== Wireless Scan Comparison ===")

#Examine each access point in the current scan
for network in current:
    ssid = network["ssid"].strip()
    bssid = network["bssid"].strip().lower()
    security = network["security"].strip().upper()

    #Find previously known access points with this SSID
    known_networks = [
        saved for saved in baseline
        if saved["ssid"].strip() == ssid
    ]

    #Find a matching BSSID among the known access points
    matching_ap = next(
        (
            saved for saved in known_networks
            if saved["bssid"].strip().lower() == bssid
        ),
        None
    )

    if not known_networks:
        print(f"\nINFO: New SSID observed: {ssid}")

    elif matching_ap is None:
        print(f"\nREVIEW: Unfamiliar BSSID for {ssid}")
        print(f"BSSID: {bssid}")
        print(f"Security: {security}")

        #Check for open or WEP security on a known SSID
        if security in ("OPEN", "WEP"):
            print("WARNING: Insecure configuration on known SSID!")

    else:
        print(f"\nKnown access point: {ssid}")

        #Check whether its advertised security has changed
        previous_security = matching_ap["security"].strip().upper()

        if security != previous_security:
            print("REVIEW: Security configuration changed!")
            print(f"Previous: {previous_security}")
            print(f"Current: {security}")