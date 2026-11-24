
import csv
from pathlib import Path
from collections import Counter

#Locate the Wi-Fi scan file
project_folder = Path(__file__).resolve().parent.parent
csv_file = project_folder / "data" / "private" / "live_wifi_scan.csv"

#Translate Biscuit security labels
security_names = {
    "WPA2_PSK": "WPA2 Personal",
    "WPA2_ENTERPRISE": "WPA2 Enterprise",
    "WPA2_WPA3_PSK": "WPA2/WPA3 Personal",
    "WPA3_PSK": "WPA3 Personal",
    "OPEN": "Open",
    "WEP": "WEP",
    "UNDEFINED": "Undefined"
}

#Read the network inventory
with open(csv_file, "r", newline="", encoding="utf-8") as file:
    networks = list(csv.DictReader(file))

security_counts = Counter()
review_count = 0

for network in networks:
    #Clean the security label
    raw_security = network["security"].strip("[]").upper()

    #Convert to a readable name
    security = security_names.get(
        raw_security, "Other / Unrecognized"
    )

    security_counts[security] += 1

    #Flag configurations requiring additional review
    if security in ("Open", "WEP", "Undefined", "Other / Unrecognized"):
        review_count += 1

print("=== Real Wi-Fi Security Assessment ===")
print(f"Unique access points: {len(networks)}")

for security, count in security_counts.items():
    print(f"{security}: {count}")

print(f"\nAccess points requiring review: {review_count}")
