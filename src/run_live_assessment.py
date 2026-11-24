
import csv
import subprocess
import sys
from pathlib import Path

#Locate our project files
project_folder = Path(__file__).resolve().parent.parent

scan_script = project_folder / "src" / "biscuit_wifi_inventory.py"
analyzer_script = project_folder / "src" / "wifi_analyzer.py"

live_csv = project_folder / "data" / "private" / "live_wifi_scan.csv"

#Bluetooth scripts and output files
bt_scan_script = project_folder / "src" / "biscuit_bt_scan.py"
bt_analyzer_script = project_folder / "src" / "bluetooth_analyzer.py"

bt_csv = project_folder / "data" / "private" / "live_bluetooth_scan.csv"
bt_report = project_folder / "data" / "private" / "bluetooth_analysis_report.txt"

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


    #Step 3: Collect Bluetooth observations
    print("\nStep 3: Collecting Bluetooth data...")

    previous_bt_time = None

    if bt_csv.exists():
        previous_bt_time = bt_csv.stat().st_mtime_ns

    bt_result = subprocess.run(
        [sys.executable, str(bt_scan_script)],
        cwd=project_folder
    )

    if bt_result.returncode != 0:
        print("ERROR: Bluetooth scanning failed.")
        return 1

    #Make sure new Bluetooth data was saved
    if not bt_csv.exists():
        print("ERROR: Bluetooth inventory not created.")
        return 1

    current_bt_time = bt_csv.stat().st_mtime_ns

    if (
        previous_bt_time is not None
        and current_bt_time <= previous_bt_time
    ):
        print("ERROR: No new Bluetooth scan data was saved.")
        return 1

    #Verify the Bluetooth inventory
    with open(bt_csv, "r", newline="",
              encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required = {
            "name", "address", "type",
            "last_signal", "strongest_signal",
            "observations"
        }

        if not required.issubset(reader.fieldnames or []):
            print("ERROR: Bluetooth CSV columns are missing.")
            return 1

        bt_count = sum(1 for row in reader)

    if bt_count == 0:
        print("ERROR: Bluetooth inventory is empty.")
        return 1

    print(f"New Bluetooth inventory verified: {bt_count} records.")

    #Step 4: Generate the Bluetooth report
    print("\nStep 4: Analyzing Bluetooth observations...")

    previous_report_time = None

    if bt_report.exists():
        previous_report_time = bt_report.stat().st_mtime_ns

    bt_analysis_result = subprocess.run(
        [sys.executable, str(bt_analyzer_script)],
        cwd=project_folder
    )

    if bt_analysis_result.returncode != 0:
        print("ERROR: Bluetooth analysis failed.")
        return 1

    #Confirm the report was actually updated
    if not bt_report.exists():
        print("ERROR: Bluetooth report was not created.")
        return 1

    if (
        previous_report_time is not None
        and bt_report.stat().st_mtime_ns <= previous_report_time
    ):
        print("ERROR: Bluetooth report was not updated.")
        return 1

    print("\n=== Wireless Assessment Complete ===")
    print("Wi-Fi security report generated successfully.")
    print("Bluetooth observation report generated successfully.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
