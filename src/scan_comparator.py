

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


#Compare current scan data against our baseline
def compare_scans():
    baseline = load_scan("baseline_wifi_scan.csv")
    current = load_scan("current_wifi_scan.csv")

    findings = []

    for network in current:
        ssid = network["ssid"].strip()
        bssid = network["bssid"].strip().lower()
        security = network["security"].strip().upper()

        #Find known access points sharing this SSID
        known_networks = [
            saved for saved in baseline
            if saved["ssid"].strip() == ssid
        ]

        #New SSIDs are not automatically suspicious
        if not known_networks:
            continue

        #Check whether this BSSID is already known
        matching_ap = next(
            (
                saved for saved in known_networks
                if saved["bssid"].strip().lower() == bssid
            ),
            None
        )

        if matching_ap is None:
            finding = (
                f"Unfamiliar BSSID for {ssid}: {bssid} "
                f"(Security: {security})"
            )

            if security in ("OPEN", "WEP"):
                finding += " - Insecure configuration on known SSID."

            findings.append(finding)

        else:
            previous_security = (
                matching_ap["security"].strip().upper()
            )

            if security != previous_security:
                finding = (
                    f"Security changed for {ssid} ({bssid}): "
                    f"{previous_security} -> {security}"
                )

                findings.append(finding)

    return findings


#Run directly for testing
if __name__ == "__main__":
    print("=== Wireless Scan Comparison ===")

    findings = compare_scans()

    if findings:
        for finding in findings:
            print(f"REVIEW: {finding}")
    else:
        print("No access point comparison findings.")
