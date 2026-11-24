
import sys
import unittest
import csv
import tempfile
from pathlib import Path
from unittest.mock import patch

#Allow tests to import files from the src folder
project_folder = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_folder / "src"))

from security_classifier import classify_security, requires_review
from scan_comparator import compare_scans


class TestSecurityClassifier(unittest.TestCase):

    def test_wpa2_classification(self):
        result = classify_security("[WPA2_PSK]")
        self.assertEqual(result, "WPA2 Personal")

    def test_wpa3_classification(self):
        result = classify_security("[WPA3_PSK]")
        self.assertEqual(result, "WPA3 Personal")

    def test_open_network(self):
        result = classify_security("[OPEN]")
        self.assertEqual(result, "Open")
        self.assertTrue(requires_review(result))

    def test_weak_wep_security(self):
        result = classify_security("[WEP]")
        self.assertEqual(result, "WEP")
        self.assertTrue(requires_review(result))

    def test_secure_network_not_flagged(self):
        result = classify_security("[WPA2_ENTERPRISE]")
        self.assertFalse(requires_review(result))

    def test_unknown_security(self):
        result = classify_security("[UNKNOWN_TYPE]")
        self.assertEqual(result, "Other / Unrecognized")
        self.assertTrue(requires_review(result))


class TestScanComparator(unittest.TestCase):

    def test_simulated_comparison(self):
        findings = compare_scans()

        #Confirm the comparator returns a list
        self.assertIsInstance(findings, list)

        #Our existing simulated scenario should produce findings
        self.assertGreater(len(findings), 0)

        #Confirm each finding contains readable text
        self.assertTrue(
            all(isinstance(f, str) and f.strip() for f in findings)
        )


if __name__ == "__main__":
    unittest.main()


class TestScanComparatorScenarios(unittest.TestCase):

    def setUp(self):
        #Our simulated authorized access point
        self.known_ap = {
            "ssid": "HomeLab",
            "bssid": "02:11:22:33:44:55",
            "security": "WPA2"
        }

    def compare_test_scans(self, baseline, current):
        #Create a temporary folder for simulated CSV files
        with tempfile.TemporaryDirectory() as folder:
            test_folder = Path(folder)

            #Write the baseline and current test scans
            test_files = [
                ("baseline_wifi_scan.csv", baseline),
                ("current_wifi_scan.csv", current)
            ]

            for filename, networks in test_files:
                file_path = test_folder / filename

                with open(file_path, "w", newline="",
                          encoding="utf-8") as file:

                    writer = csv.DictWriter(
                        file,
                        fieldnames=["ssid", "bssid", "security"]
                    )

                    writer.writeheader()
                    writer.writerows(networks)

            #Temporarily use our test folder
            with patch("scan_comparator.data_folder", test_folder):
                return compare_scans()

    #Test 1: Known AP changes security configuration
    def test_security_change(self):
        changed_ap = self.known_ap.copy()
        changed_ap["security"] = "Open"

        findings = self.compare_test_scans(
            [self.known_ap],
            [changed_ap]
        )

        self.assertEqual(len(findings), 1)
        self.assertIn("WPA2 -> OPEN", findings[0])

    #Test 2: Unfamiliar BSSID uses a known SSID
    def test_unfamiliar_bssid(self):
        unfamiliar_ap = self.known_ap.copy()
        unfamiliar_ap["bssid"] = "02:AA:BB:CC:DD:01"

        findings = self.compare_test_scans(
            [self.known_ap],
            [unfamiliar_ap]
        )

        self.assertEqual(len(findings), 1)
        self.assertIn("Unfamiliar BSSID", findings[0])

    #Test 3: Unfamiliar BSSID also uses Open security
    def test_unfamiliar_open_ap(self):
        unfamiliar_ap = self.known_ap.copy()
        unfamiliar_ap["bssid"] = "02:AA:BB:CC:DD:01"
        unfamiliar_ap["security"] = "Open"

        findings = self.compare_test_scans(
            [self.known_ap],
            [unfamiliar_ap]
        )

        self.assertEqual(len(findings), 1)
        self.assertIn("Insecure configuration", findings[0])

    #Test 4: Known access point remains unchanged
    def test_unchanged_ap(self):
        findings = self.compare_test_scans(
            [self.known_ap],
            [self.known_ap.copy()]
        )

        self.assertEqual(len(findings), 0)

    #Test 5: Unrelated network should not be flagged
    def test_unrelated_ssid(self):
        other_ap = {
            "ssid": "CoffeeShop",
            "bssid": "02:22:33:44:55:66",
            "security": "Open"
        }

        findings = self.compare_test_scans(
            [self.known_ap],
            [other_ap]
        )

        self.assertEqual(len(findings), 0)
