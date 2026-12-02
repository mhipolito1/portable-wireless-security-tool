
# Portable Wireless Security Tool

A personal project focused on developing a portable wireless penetration testing and security analysis device. *Biscuit DIY*

## Project Overview

This project uses the LILYGO T-Dongle C5 (ESP32-C5) and Biscuit DIY firmware to explore wireless security testing.

The project contains Python software for wireless data analysis, threat detection, and security reporting.

## Hardware
- LILYGO T-Dongle C5 (ESP32-C5 microcontroller)
- MicroSD storage (Optional; required for certain features)

## Software
- Python
- Visual Studio Code
- Bleak (Bluetooth Low Energy library)
- Biscuit DIY firmware

## Features
- Wi-Fi Network Discovery and Security Analysis 
  - Collects real Wi-Fi observations from the LILYGO.
  - Identifies unique access points using their BSSIDs.
  - Records SSIDs, BSSIDs, signal strength, channels, and security configurations.
  - Classifies security types including WPA2, WPA3, Open, and WEP.
  - Flags potentially insecure or unrecognized configurations for further review.
  - Generates Wi-Fi security assessment reports.
- Bluetooth Device Discovery and Analysis
  - Collects real Bluetooth observations from the LILYGO.
  - Organizes devices by observed Bluetooth address and type.
  - Records device names, signal strength, and observation counts.
  - Generates Bluetooth observation reports.
- Wi-Fi Baseline Comparison (In Progress)
  - Compares baseline and current Wi-Fi scans.
  - Detects unfamiliar BSSIDs advertising known SSIDs.
  - Identifies changes in advertised security configurations.
  - Uses simulated data to demonstrate detection without modifying real networks.

## Project Structure

The Python application is organized into separate scripts for scanning, analysis, and reporting.

- src/run_live_assessment.py — Runs the complete Wi-Fi and Bluetooth assessment.
- src/biscuit_wifi_inventory.py and src/biscuit_bt_scan.py — Collect and organize wireless observations.
- src/wifi_analyzer.py and src/bluetooth_analyzer.py — Analyze collected data and generate reports.
- src/security_classifier.py — Classifies Wi-Fi security configurations.
- src/scan_comparator.py — STILL TESTING: Currently compares simulated Wi-Fi scans.
- tests/ — Contains automated Python tests.
- data/ — Contains simulated datasets and a private directory for live observations.

## Project Status

- Installed Biscuit DIY firmware on the LILYGO T-Dongle C5.
- Successfully connected the device to the Biscuit Manager application via Bluetooth.
- Developed a Wi-Fi security analyzer to identify weak encryption and potentially suspicious access points.
- Integrated real Wi-Fi and Bluetooth scan data from the LILYGO into the Python application for automated analysis and reporting.
- Future improvements include integrating real Wi-Fi scans into comparison feature and improving Bluetooth connection reliability. 

## Disclaimer

Wireless security testing will be conducted only on authorized devices and networks in controlled environments.
