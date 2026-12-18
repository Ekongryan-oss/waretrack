"""The manager class for the WareTrack system."""

from datetime import date

from exceptions import DoubleCountingError, UnknownRecordError


class Warehouse:
    """Holds all the items, suppliers and storage locations."""

    DAILY_FEE = 0.50  # charged per item per day once free days run out

    def __init__(self):
        """Create an empty warehouse."""
        self.items = {}
        self.locations = {}
        self.suppliers = {}

    def add_item(self, item):
        """Add an item, checking its IDs and the space available."""
        if item.item_id in self.items:
            raise DoubleCountingError(
                f"{item.item_id} is already in the warehouse."
            )
        supplier = self.suppliers.get(item.supplier_id)
        if supplier is None:
            raise UnknownRecordError(
                f"Supplier '{item.supplier_id}' not found."
            )
        location = self.locations.get(item.location)
        if location is None:
            raise UnknownRecordError(f"Location '{item.location}' not found.")
        location.add_stock(1)
        supplier.add_item(item)
        self.items[item.item_id] = item

    def link_items(self):
        """Attach each loaded item to its supplier's list of items."""
        for item in self.items.values():
            supplier = self.suppliers.get(item.supplier_id)
            if supplier is not None:
                supplier.add_item(item)

    def check_out_item(self, item_id):
        """Mark an item as gone and free its space; False if already out."""
        item = self.items.get(item_id)
        if item is None:
            raise UnknownRecordError(f"Item '{item_id}' not found.")
        if item.checked_out:
            return False
        location = self.locations.get(item.location)
        if location is not None:
            location.remove_stock(1)
        item.check_out()
        return True

    def items_by_supplier(self, supplier_id):
        """Return the items brought in by a given supplier."""
        found = []
        for item in self.items.values():
            if item.supplier_id == supplier_id:
                found.append(item)
        return found

    def time_expired(self, today=None):
        """Return a text line for each item in stock past its expiry."""
        today = today or date.today()
        lines = []
        for item in self.items.values():
            if not item.checked_out and item.expiry_date() < today:
                days_past = (today - item.expiry_date()).days
                lines.append(f"{item.item_id}: {item.supplier_id}, "
                             f"{days_past} day(s) past")
        return lines

    def free_days_remaining(self, item, today=None):
        """Return free storage days left (negative once fees apply)."""
        today = today or date.today()
        supplier = self.suppliers.get(item.supplier_id)
        if supplier is None:
            raise UnknownRecordError(
                f"Supplier '{item.supplier_id}' not found."
            )
        days_stored = (today - item.date_received).days
        return supplier.free_storage_days - days_stored

    def storage_fee(self, item, today=None):
        """Return the fee owed so far (0 while free days remain)."""
        overdue_days = max(0, -self.free_days_remaining(item, today))
        return overdue_days * self.DAILY_FEE

    def fee_report(self, today=None):
        """Return a text line of free days and fees for each item in stock."""
        today = today or date.today()
        lines = []
        for item in self.items.values():
            if item.checked_out:
                continue
            days_left = self.free_days_remaining(item, today)
            fee = self.storage_fee(item, today)
            if days_left >= 0:
                state = f"{days_left} free day(s) left"
            else:
                state = f"fees applying for {-days_left} day(s)"
            lines.append(f"{item.item_id}: {state}, fee owed {fee:.2f}")
        return lines

    def total_items(self):
        """Return the number of items recorded in the warehouse."""
        return len(self.items)

    def storage_spaces(self):
        """Return the number of storage locations in the warehouse."""
        return len(self.locations)

    def top_client(self):
        """Return the ID of the supplier with the most items."""
        counts = {}
        for item in self.items.values():
            counts[item.supplier_id] = counts.get(item.supplier_id, 0) + 1

        best_id = None
        best_count = 0
        for supplier_id, count in counts.items():
            if count > best_count:
                best_id = supplier_id
                best_count = count
        return best_id
