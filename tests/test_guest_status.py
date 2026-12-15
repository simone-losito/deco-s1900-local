"""Run with python -m unittest discover -s tests."""
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
guest_status = runpy.run_path(str(ROOT / "custom_components/deco_s1900_local/helpers.py"))["guest_status"]


class GuestStatusTests(unittest.TestCase):
    def test_guest_off_host_on(self):
        self.assertEqual(guest_status({"wireless": {"band2_4": {
            "host": {"enable": True}, "guest": {"enable": False}}}}), "Off")

    def test_both_on(self):
        self.assertEqual(guest_status({"wireless": {"result": {
            "band2_4": {"guest": {"enable": True}},
            "band5_1": {"guest": {"enable": True}}}}}), "On")

    def test_mixed(self):
        self.assertEqual(guest_status({"wireless": {
            "band2_4": {"guest": {"enable": True}},
            "band5_1": {"guest": {"enable": False}}}}), "Partial")

    def test_unknown(self):
        self.assertEqual(guest_status({"wireless": {"host": {"enable": True}}}), "Unknown")

    def test_string(self):
        self.assertEqual(guest_status({"wireless": {"guest": {"enable": "false"}}}), "Off")
