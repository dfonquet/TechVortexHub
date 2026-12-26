#!/usr/bin/env python3
"""Regression tests for the offline lab facts. Standard library only, no device access."""

import sys
import tempfile
import unittest
from pathlib import Path

AUTOMATION_DIR = Path(__file__).resolve().parents[1]
CONFIG_DIR = AUTOMATION_DIR.parent / "full-configs"
sys.path.insert(0, str(AUTOMATION_DIR / "scripts"))

from build_lab_facts import parse_config  # noqa: E402
from validate_lab_facts import validate_duplicate_interface_ips  # noqa: E402

PE_1 = """hostname PE-1
interface GigabitEthernet0/0/0/2
 vrf CUST-A
 ipv4 address 192.0.2.5 255.255.255.252
!
end
"""
P1 = """hostname P1
interface GigabitEthernet0/0/0/2
 ipv4 address 10.0.13.6 255.255.255.254
!
prefix-set EXAMPLE
  10.0.0.0/8
end-set
!
interface GigabitEthernet0/0/0/3
 ipv4 address 10.0.14.8 255.255.255.254
!
end
"""
NOTES = """
PE-1
conf t
interface GigabitEthernet0/0/0/2
 vrf CUST-A
 ipv4 address 192.0.2.5 255.255.255.252
commit
end
"""


class LabFactsTest(unittest.TestCase):
    def parse(self, *configs):
        with tempfile.TemporaryDirectory() as directory:
            devices = {}
            for number, text in enumerate(configs):
                path = Path(directory) / f"device-{number}.txt"
                path.write_text(text, encoding="utf-8")
                facts = parse_config(path)
                devices[facts["hostname"]] = facts
            return devices

    def test_notes_after_the_configuration_are_ignored(self):
        devices = self.parse(P1 + NOTES, PE_1)
        interfaces = devices["P1"]["interfaces"]
        self.assertEqual(interfaces["GigabitEthernet0/0/0/2"]["ipv4"], "10.0.13.6/31")
        self.assertFalse(devices["P1"]["protocols"]["vrf"])
        self.assertEqual(validate_duplicate_interface_ips(devices), [])

    def test_end_set_does_not_stop_the_parser(self):
        interfaces = self.parse(P1)["P1"]["interfaces"]
        self.assertEqual(interfaces["GigabitEthernet0/0/0/3"]["ipv4"], "10.0.14.8/31")

    def test_real_duplicates_are_reported(self):
        repeated = P1.replace("10.0.13.6 255.255.255.254", "192.0.2.5 255.255.255.252")
        warnings = validate_duplicate_interface_ips(self.parse(repeated, PE_1))
        self.assertEqual(len(warnings), 1)
        self.assertIn("192.0.2.5/30", warnings[0])

    def test_configuration_without_end_is_read_completely(self):
        interfaces = self.parse(P1.removesuffix("end\n"))["P1"]["interfaces"]
        self.assertEqual(len(interfaces), 2)

    def test_lab_files(self):
        devices = {f["hostname"]: f for f in map(parse_config, sorted(CONFIG_DIR.glob("*.txt")))}
        self.assertEqual(len(devices), 20)
        self.assertEqual(devices["P1"]["interfaces"]["GigabitEthernet0/0/0/2"]["ipv4"], "10.0.13.6/31")
        self.assertEqual(devices["PE-1"]["interfaces"]["GigabitEthernet0/0/0/2"]["ipv4"], "192.0.2.5/30")
        self.assertEqual(validate_duplicate_interface_ips(devices), [])


if __name__ == "__main__":
    unittest.main()
