"""Data models for the WareTrack warehouse system."""

from datetime import date, timedelta

from exceptions import LimitExceededError


class Item:
    """An item stored in the warehouse."""

    def __init__(self, item_id, supplier_id, date_received,
                 shelf_life_days, location, checked_out=False):
        """Create an item.

        Args:
            item_id: Unique item ID.
            supplier_id: ID of the supplier who brought it in.
            date_received: The date the item arrived (a datetime.date).
            shelf_life_days: Days the item stays fresh after arrival.
            location: The ID of the location where it is kept.
            checked_out: True only if the item has left the warehouse.
        """
        self.item_id = item_id
        self.supplier_id = supplier_id
        self.date_received = date_received
        self.shelf_life_days = int(shelf_life_days)
        self.location = location
        self.checked_out = checked_out

    def item_location(self):
        """Return where the item is in the warehouse."""
        return self.location

    def expiry_date(self):
        """Return the date the item stops being fresh."""
        return self.date_received + timedelta(days=self.shelf_life_days)

    def days_until_expiry(self, today=None):
        """Return days left before expiry (negative if already expired)."""
        today = today or date.today()
        return (self.expiry_date() - today).days

    def is_fresh(self, today=None):
        """Return True if the item has not yet expired."""
        return self.days_until_expiry(today) >= 0

    def time_remaining_text(self, today=None):
        """Return the time left as years, months and days."""
        days = self.days_until_expiry(today)
        if days < 0:
            return "Expired"
        years, days = divmod(days, 365)
        months, days = divmod(days, 30)
        return f"{years} year(s), {months} month(s), {days} day(s)"

    def check_out(self):
        """Mark the item as having left the warehouse."""
        self.checked_out = True

    def to_dict(self):
        """Return the item as a dictionary for saving to CSV."""
        return {
            "item_id": self.item_id,
            "supplier_id": self.supplier_id,
            "date_received": self.date_received.isoformat(),
            "shelf_life_days": self.shelf_life_days,
            "location": self.location,
            "checked_out": self.checked_out,
        }

    @classmethod
    def from_dict(cls, data):
        """Build an item from a dictionary loaded from CSV."""
        return cls(
            data["item_id"],
            data["supplier_id"],
            date.fromisoformat(data["date_received"]),
            data["shelf_life_days"],
            data["location"],
            data["checked_out"] == "True",
        )


class Supplier:
    """A person or company that brings items into the warehouse."""

    def __init__(self, supplier_id, name, contact, free_storage_days=7):
        """Create a supplier.

        Args:
            supplier_id: Unique supplier ID.
            name: Name of the supplier.
            contact: Phone number or email of the supplier.
            free_storage_days: Days of free storage before fees start.
        """
        self.supplier_id = supplier_id
        self.name = name
        self.contact = contact
        self.free_storage_days = int(free_storage_days)
        self.items = []

    def add_item(self, item):
        """Record an item brought in by this supplier."""
        self.items.append(item)

    def get_items(self):
        """Return the list of items this supplier has brought in."""
        return self.items

    def total_items(self):
        """Return how many items this supplier has brought in."""
        return len(self.items)

    def to_dict(self):
        """Return the supplier as a dictionary for saving to CSV."""
        return {
            "supplier_id": self.supplier_id,
            "name": self.name,
            "contact": self.contact,
            "free_storage_days": self.free_storage_days,
        }

    @classmethod
    def from_dict(cls, data):
        """Build a supplier from a dictionary loaded from CSV."""
        return cls(
            data["supplier_id"],
            data["name"],
            data["contact"],
            data["free_storage_days"],
        )


class StorageLocation:
    """A place in the warehouse where items are kept."""

    def __init__(self, location_id, zone, capacity,
                 temperature_controlled=False, used=0):
        """Create a storage location.

        Args:
            location_id: Unique location ID.
            zone: The section of the warehouse.
            capacity: Maximum number of units it can hold.
            temperature_controlled: True if the area is kept cold.
            used: Number of units currently stored.
        """
        self.location_id = location_id
        self.zone = zone
        self.capacity = int(capacity)
        self.temperature_controlled = temperature_controlled
        self.used = int(used)

    def free_capacity(self):
        """Return how many more units this location can hold."""
        return self.capacity - self.used

    def can_store(self, quantity):
        """Return True if the quantity fits in the free space."""
        return quantity <= self.free_capacity()

    def add_stock(self, quantity):
        """Add units, raising an error if there is not enough room."""
        if not self.can_store(quantity):
            raise LimitExceededError(
                f"{self.location_id} has room for {self.free_capacity()} "
                f"units, but {quantity} were requested."
            )
        self.used += quantity

    def remove_stock(self, quantity):
        """Remove units when items leave the location."""
        if quantity > self.used:
            raise ValueError("Cannot remove more than is stored.")
        self.used -= quantity

    def to_dict(self):
        """Return the location as a dictionary for saving to CSV."""
        return {
            "location_id": self.location_id,
            "zone": self.zone,
            "capacity": self.capacity,
            "temperature_controlled": self.temperature_controlled,
            "used": self.used,
        }

    @classmethod
    def from_dict(cls, data):
        """Build a location from a dictionary loaded from CSV."""
        return cls(
            data["location_id"],
            data["zone"],
            data["capacity"],
            data["temperature_controlled"] == "True",
            data["used"],
        )
