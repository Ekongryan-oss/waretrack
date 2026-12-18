"""Loading and saving WareTrack data from CSV files."""

import csv

from exceptions import DoubleCountingError
from models import Item, StorageLocation, Supplier


def load_items(filename):
    """Return the items in a CSV file as a dict keyed by item ID."""
    items = {}
    try:
        with open(filename, newline="") as file:
            for row in csv.DictReader(file):
                item = Item.from_dict(row)
                if item.item_id in items:
                    raise DoubleCountingError(
                        f"{item.item_id} appears more than once."
                    )
                items[item.item_id] = item
    except FileNotFoundError:
        print(f"{filename} not found, starting with zero items.")
    return items


def save_items(filename, items):
    """Commit all the items to a CSV file."""
    fieldnames = ["item_id", "supplier_id", "date_received",
                  "shelf_life_days", "location", "checked_out"]
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for item in items.values():
            writer.writerow(item.to_dict())


def load_suppliers(filename):
    """Return the suppliers in a CSV file as a dict keyed by supplier ID."""
    suppliers = {}
    try:
        with open(filename, newline="") as file:
            for row in csv.DictReader(file):
                supplier = Supplier.from_dict(row)
                suppliers[supplier.supplier_id] = supplier
    except FileNotFoundError:
        print(f"{filename} not found, starting with zero suppliers.")
    return suppliers


def save_suppliers(filename, suppliers):
    """Write all the suppliers to a CSV file."""
    fieldnames = ["supplier_id", "name", "contact", "free_storage_days"]
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for supplier in suppliers.values():
            writer.writerow(supplier.to_dict())


def load_locations(filename):
    """Return the locations in a CSV file as a dict keyed by location ID."""
    locations = {}
    try:
        with open(filename, newline="") as file:
            for row in csv.DictReader(file):
                location = StorageLocation.from_dict(row)
                locations[location.location_id] = location
    except FileNotFoundError:
        print(f"{filename} not found, starting with zero locations.")
    return locations


def save_locations(filename, locations):
    """Write all the storage locations to a CSV file."""
    fieldnames = ["location_id", "zone", "capacity",
                  "temperature_controlled", "used"]
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for location in locations.values():
            writer.writerow(location.to_dict())
