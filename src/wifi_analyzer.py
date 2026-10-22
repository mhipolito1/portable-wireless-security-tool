# Sample Wi-Fi networks for testing our analyzer
networks = [
    {"ssid": "HomeLab", "security": "WPA3", "signal": -45},
    {"ssid": "GuestNetwork", "security": "WPA2", "signal": -62},
    {"ssid": "TestNetwork", "security": "Open", "signal": -70}
]

print("=== Wireless Security Analysis ===")

for network in networks:
    print(f"\nNetwork: {network['ssid']}")
    print(f"Security: {network['security']}")
    print(f"Signal: {network['signal']} dBm")

    if network["security"] == "Open":
        print("WARNING: Open network detected!")
    else:
        print("Encrypted network advertised.")