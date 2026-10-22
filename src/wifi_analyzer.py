

import csv
from pathlib import Path
from datetime import datetime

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

#Store security findings for our report
findings = []

print("=== Wireless Security Analysis ===")

#Open the CSV file and read its information
with open(csv_file, mode="r", newline="", encoding="utf-8") as file:
    networks =csv.DictReader(file)

    for network in networks:
        ssid = network["ssid"]
        security = network["security"].strip()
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
            finding = f"{ssid}: Open wireless network detected."
            findings.append(finding)
            print("WARNING:", finding)
        elif security == "WEP":
            finding = f"{ssid}: Outdated WEP encryption detected."
            findings.append(finding)
            print("WARNING:", finding)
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

#Create the reports folder if it doesn't exist
reports_folder = project_folder / "reports"
reports_folder.mkdir(exist_ok=True)

#Define where to save the report
report_file = reports_folder / "wifi_security_report.txt"

#Build the report
report_lines = [
    "WIRELESS SECURITY ASSESSMENT REPORT",
    "=" * 40,
    f"Generated: {datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}",
    "Data Source: Simulated Wi-Fi scan CSV",
    "",
    f"Total networks scanned: {total_networks}",
    f"Networks requiring review: {flagged_networks}",
    "",
    "SECURITY CONFIGURATION SUMMARY"
]

for security, count in security_counts.items():
    report_lines.append(f"{security}: {count}")

report_lines.append("")
report_lines.append("SECURITY FINDINGS")

if findings:
    for finding in findings:
        report_lines.append(f"- {finding}")
else:
    report_lines.append("No Open or WEP networks detected.")

report_lines.extend([
    "",
    "SECURITY RECOMMENDATIONS",
    "- Review open networks and their intended use.",
    "- Replace WEP with WPA2-AES or WPA3.",
    "- Verify encryption settings and network ownership.",
    "",
    #Remove once testing with real data
    "NOTE: These findings are based on simulated data.",
    "Additional testing is needed to verify actual risks."
])

#Save the report
report_file.write_text(
    "\n".join(report_lines) + "\n",
    encoding="utf-8"
)

print(f"\nReport saved to: {report_file}")