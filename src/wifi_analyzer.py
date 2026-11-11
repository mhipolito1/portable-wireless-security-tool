


import csv
from pathlib import Path
from datetime import datetime

#Import the comparison function
from scan_comparator import compare_scans

#Locate the new CSV file created in the data folder
project_folder = Path(__file__).resolve().parent.parent
csv_file = project_folder / "data" / "sample_wifi_scan.csv"

security_counts = {
    "WPA3": 0,
    "WPA2": 0,
    "Open": 0,
    "WEP": 0,
    "Other": 0
}

findings = []

print("=== Wireless Security Analysis ===")

#Open the CSV file and read its information
with open(csv_file, mode="r", newline="",
          encoding="utf-8-sig") as file:

    networks = csv.DictReader(file)

    for network in networks:
        ssid = network["ssid"]
        security = network["security"].strip()
        signal = network["signal"]

        print(f"\nNetwork: {ssid}")
        print(f"Security: {security}")
        print(f"Signal: {signal} dBm")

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

        elif security in ("WPA2", "WPA3"):
            print("Encrypted network advertised.")

        else:
            print("NOTICE: Unknown security configuration.")


#Calculate assessment results
total_networks = sum(security_counts.values())
flagged_networks = len(findings)

print("\n=== Security Assessment Summary ===")
print(f"Total networks analyzed: {total_networks}")

for security, count in security_counts.items():
    print(f"{security}: {count}")

print(f"Networks requiring review: {flagged_networks}")


#Run the suspicious access point detector
print("\n=== Access Point Comparison ===")

comparison_findings = compare_scans()

if comparison_findings:
    for finding in comparison_findings:
        print(f"REVIEW: {finding}")
else:
    print("No access point comparison findings.")


#Create the reports folder if it doesn't exist
reports_folder = project_folder / "reports"
reports_folder.mkdir(exist_ok=True)

report_file = reports_folder / "wifi_security_report.txt"


#Build the report
report_lines = [
    "WIRELESS SECURITY ASSESSMENT REPORT",
    "=" * 40,
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    "Data source: Simulated Wi-Fi scan files",
    "",
    "BASIC SECURITY ASSESSMENT",
    f"Networks analyzed: {total_networks}",
    f"Networks requiring review: {flagged_networks}",
    ""
]

for security, count in security_counts.items():
    report_lines.append(f"{security}: {count}")


#Include basic security findings
report_lines.append("")
report_lines.append("BASIC SECURITY FINDINGS")

if findings:
    for finding in findings:
        report_lines.append(f"- {finding}")
else:
    report_lines.append("No Open or WEP networks detected.")


#Include access point comparison results
report_lines.append("")
report_lines.append("SUSPICIOUS ACCESS POINT FINDINGS")
report_lines.append(
    "Compared baseline_wifi_scan.csv against current_wifi_scan.csv"
)

if comparison_findings:
    for finding in comparison_findings:
        report_lines.append(f"- {finding}")
else:
    report_lines.append("No access point comparison findings.")


#Add security recommendations
report_lines.extend([
    "",
    "SECURITY RECOMMENDATIONS",
    "- Review open networks and their intended use.",
    "- Replace WEP with WPA2-AES or WPA3.",
    "- Investigate unfamiliar access points advertising known SSIDs.",
    "- Verify unexpected changes in wireless security settings.",
    "",
    "NOTE: This assessment uses simulated data.",
    "The basic analysis and AP comparison use separate input files.",
    "Detected indicators do not prove an Evil Twin attack."
])


# Write/Save report to file
report_file.write_text(
    "\n".join(report_lines) + "\n",
    encoding="utf-8"
)

print(f"\nReport saved to: {report_file}")
