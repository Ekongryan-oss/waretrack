"""Tests for the Warehouse fee and capacity rules."""

import unittest
from datetime import date

from exceptions import DoubleCountingError, LimitExceededError
from models import Item, StorageLocation, Supplier
from warehouse import Warehouse


def make_item(item_id):
    """Return a test item received on 2026-12-01 at location C1."""
    return Item(item_id, "S1", date(2026, 12, 1), 30, "C1")


class TestWarehouse(unittest.TestCase):
    """Check the fee, duplicate and capacity rules."""

    def setUp(self):
        """Build a fresh in-memory warehouse before every test."""
        self.warehouse = Warehouse()
        self.warehouse.suppliers["S1"] = Supplier(
            "S1", "Acme Foods", "acme@example.com", 7)
        self.warehouse.locations["C1"] = StorageLocation(
            "C1", "Cold room", 2, True)

    def test_no_fee_while_free_days_remain(self):
        item = make_item("I1")
        self.warehouse.add_item(item)
        fee = self.warehouse.storage_fee(item, date(2026, 12, 5))
        self.assertEqual(fee, 0)
        # Last free day: 7 days stored, 0 free days left, still no fee
        fee = self.warehouse.storage_fee(item, date(2026, 12, 8))
        self.assertEqual(fee, 0)

    def test_fee_after_free_days_run_out(self):
        item = make_item("I1")
        self.warehouse.add_item(item)
        # First day over: 1 day x 0.50
        fee = self.warehouse.storage_fee(item, date(2026, 12, 9))
        self.assertEqual(fee, 0.5)
        # 4 days over: 4 x 0.50
        fee = self.warehouse.storage_fee(item, date(2026, 12, 12))
        self.assertEqual(fee, 2.0)

    def test_duplicate_item_raises_error(self):
        self.warehouse.add_item(make_item("I1"))
        with self.assertRaises(DoubleCountingError):
            self.warehouse.add_item(make_item("I1"))

    def test_full_location_raises_error(self):
        self.warehouse.add_item(make_item("I1"))
        self.warehouse.add_item(make_item("I2"))
        with self.assertRaises(LimitExceededError):
            self.warehouse.add_item(make_item("I3"))


if __name__ == "__main__":
    unittest.main()
