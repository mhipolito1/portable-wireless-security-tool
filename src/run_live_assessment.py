
import csv
import subprocess
import sys
from pathlib import Path

#Locate our project files
project_folder = Path(__file__).resolve().parent.parent

scan_script = project_folder / "src" / "biscuit_wifi_inventory.py"
analyzer_script = project_folder / "src" / "wifi_analyzer.py"

live_csv = project_folder / "data" / "private" / "live_wifi_scan.csv"


def main():
    print("=== Automated Wireless Security Assessment ===")

    #Record when the previous scan file was modified
    previous_time = None

    if live_csv.exists():
        previous_time = live_csv.stat().st_mtime_ns

    #Step 1: Collect Wi-Fi data from Biscuit
    print("\nStep 1: Collecting wireless data...")

    scan_result = subprocess.run(
        [sys.executable, str(scan_script)],
        cwd=project_folder
    )

    #Stop if the scanning program failed
    if scan_result.returncode != 0:
        print("ERROR: The scanning program failed.")
        return 1

    #Check that the scan produced a CSV file
    if not live_csv.exists():
        print("ERROR: No Wi-Fi scan file was created.")
        return 1

    #Check whether the file was updated
    current_time = live_csv.stat().st_mtime_ns

    if previous_time is not None and current_time <= previous_time:
        print("ERROR: No new scan data was saved.")
        print("The previous scan file will not be analyzed.")
        return 1

    #Check that the CSV contains usable records
    with open(live_csv, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        required = {"ssid", "bssid", "security"}

        if not required.issubset(reader.fieldnames or []):
            print("ERROR: Required CSV columns are missing.")
            return 1

        record_count = sum(1 for row in reader)

    if record_count == 0:
        print("ERROR: The scan contains no records.")
        return 1

    print(f"New scan verified: {record_count} access points.")

    #Step 2: Analyze the collected Wi-Fi data
    print("\nStep 2: Analyzing wireless security...")

    analysis_result = subprocess.run(
        [
            sys.executable,
            str(analyzer_script),
            "--mode",
            "live"
        ],
        cwd=project_folder
    )

    if analysis_result.returncode != 0:
        print("ERROR: Security analysis failed.")
        return 1

    print("\n=== Assessment Complete ===")
    print("Live Wi-Fi report generated successfully.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
