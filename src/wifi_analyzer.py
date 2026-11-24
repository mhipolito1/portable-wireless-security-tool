
import csv
import argparse
from pathlib import Path
from datetime import datetime
from collections import Counter

from security_classifier import classify_security, requires_review
from scan_comparator import compare_scans

#Locate the main project folder
project_folder = Path(__file__).resolve().parent.parent


#Choose the data mode from the command line
parser = argparse.ArgumentParser(
    description="Analyze Wi-Fi security data"
)

parser.add_argument(
    "--mode",
    choices=["live", "sample"],
    default="live"
)

args = parser.parse_args()
DATA_MODE = args.mode

if DATA_MODE == "live":
    csv_file = project_folder / "data" / "private" / "live_wifi_scan.csv"
    report_file = project_folder / "data" / "private" / "live_wifi_report.txt"
else:
    csv_file = project_folder / "data" / "sample_wifi_scan.csv"
    report_file = project_folder / "reports" / "wifi_security_report.txt"

#Make sure the input file exists
if not csv_file.exists():
    raise FileNotFoundError(f"Cannot find scan file: {csv_file}")

#Keep track of security configurations and findings
security_counts = Counter()
findings = []
total_networks = 0

print("=== Wireless Security Analysis ===")
print(f"Mode: {DATA_MODE}")

#Read the selected Wi-Fi scan file
with open(csv_file, "r", newline="", encoding="utf-8-sig") as file:
    networks = csv.DictReader(file)

    required_columns = {"ssid", "security", "signal"}

    if not required_columns.issubset(networks.fieldnames or []):
        raise ValueError("CSV is missing required columns.")

    for network in networks:
        total_networks += 1

        ssid = network["ssid"].strip() or "(Hidden SSID)"
        security = classify_security(network["security"])

        #Count this security category
        security_counts[security] += 1

        #Identify configurations requiring review
        if requires_review(security):
            finding = (
                f"{ssid}: {security} configuration requires review."
            )

            findings.append(finding)

#Display the security summary
print("\n=== Security Assessment Summary ===")
print(f"Access point records analyzed: {total_networks}")

for security, count in security_counts.items():
    print(f"{security}: {count}")

print(f"\nAccess points requiring review: {len(findings)}")

#Only use simulated baseline comparison in sample mode
comparison_findings = []

if DATA_MODE == "sample":
    comparison_findings = compare_scans()

#Generate the assessment report
report_lines = [
    "WIRELESS SECURITY ASSESSMENT REPORT",
    "=" * 40,
    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    f"Data mode: {DATA_MODE}",
    f"Source file: {csv_file.name}",
    "",
    "SECURITY ASSESSMENT SUMMARY",
    f"Access point records analyzed: {total_networks}",
    f"Access points requiring review: {len(findings)}",
    "",
    "SECURITY CONFIGURATIONS"
]

for security, count in security_counts.items():
    report_lines.append(f"{security}: {count}")

report_lines.append("")
report_lines.append("SECURITY FINDINGS")

if findings:
    for finding in findings:
        report_lines.append(f"- {finding}")
else:
    report_lines.append("No configurations flagged by current rules.")

report_lines.append("")
report_lines.append("ACCESS POINT COMPARISON")

if DATA_MODE == "sample":
    report_lines.append("Simulated baseline comparison:")

    if comparison_findings:
        for finding in comparison_findings:
            report_lines.append(f"- {finding}")
    else:
        report_lines.append("No comparison findings.")
else:
    report_lines.append(
        "Not performed. An authorized baseline is required."
    )

report_lines.extend([
    "",
    "SECURITY RECOMMENDATIONS",
    "- Review open networks and verify their intended use.",
    "- Replace outdated WEP configurations if identified.",
    "- Investigate undefined or unrecognized security settings.",
    "- Verify access point ownership before assessing risk.",
    "",
    "NOTE: Findings indicate configurations for review,",
    "not confirmed vulnerabilities or attacks."
])

if DATA_MODE == "sample":
    report_lines.append("Assessment uses simulated data.")
else:
    report_lines.append("Assessment uses observed wireless data.")

#Create the report directory if needed
report_file.parent.mkdir(parents=True, exist_ok=True)

#Save the completed report
report_file.write_text(
    "\n".join(report_lines) + "\n",
    encoding="utf-8"
)

print(f"\nReport saved to: {report_file}")
