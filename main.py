"""Command-line menu interface for the WareTrack warehouse system."""

from datetime import date

from exceptions import DoubleCountingError, WareTrackError
from models import Item
from storage import (load_items, load_locations, load_suppliers,
                     save_items, save_locations, save_suppliers)
from warehouse import Warehouse

ITEMS_CSV = "data/items.csv"
SUPPLIERS_CSV = "data/suppliers.csv"
LOCATIONS_CSV = "data/locations.csv"


def prompt_text(label):
    """Keep asking until the user types something that is not empty."""
    while True:
        value = input(label).strip()
        if value:
            return value
        print("This cannot be empty.")


def prompt_date(label):
    """Keep asking until the user types a valid YYYY-MM-DD date."""
    while True:
        try:
            return date.fromisoformat(input(label).strip())
        except ValueError:
            print("Please use the format YYYY-MM-DD, e.g. 2026-12-16.")


def prompt_int(label):
    """Keep asking until the user types a whole number above zero."""
    while True:
        try:
            number = int(input(label).strip())
        except ValueError:
            print("Please type a whole number.")
            continue
        if number > 0:
            return number
        print("The number must be greater than zero.")


def receive_item(warehouse):
    """Collect item details from the user and add the item."""
    item = Item(
        item_id=prompt_text("Enter item ID: "),
        supplier_id=prompt_text("Enter supplier ID: "),
        date_received=prompt_date("Enter date received (YYYY-MM-DD): "),
        shelf_life_days=prompt_int("Enter shelf life in days: "),
        location=prompt_text("Enter storage location ID: "),
    )
    warehouse.add_item(item)
    print(f"Added item '{item.item_id}' from supplier "
          f"'{item.supplier_id}'.")


def view_items_by_supplier(warehouse):
    """Display all items recorded for a specific supplier."""
    supplier_id = prompt_text("Enter supplier ID to filter by: ")
    matches = warehouse.items_by_supplier(supplier_id)
    if not matches:
        print(f"No items found for supplier '{supplier_id}'.")
        return

    print(f"\nItems for supplier '{supplier_id}':")
    for item in matches:
        status = "Checked out" if item.checked_out else "In stock"
        print(
            f"- {item.item_id} | Loc: {item.location} | "
            f"Received: {item.date_received.isoformat()} | "
            f"Expires: {item.expiry_date().isoformat()} | {status}"
        )


def view_expired_items(warehouse):
    """Display items in stock that are past their expiry date."""
    expired_lines = warehouse.time_expired()
    if not expired_lines:
        print("No items are past their expiry date.")
        return

    print("\nExpired items:")
    for line in expired_lines:
        print(f"- {line}")


def view_fee_report(warehouse):
    """Display free storage days left and fees owed for each item."""
    lines = warehouse.fee_report()
    if not lines:
        print("There are no items in stock.")
        return

    print("\nStorage fees:")
    for line in lines:
        print(f"- {line}")


def check_out_item(warehouse):
    """Mark an existing item as checked out."""
    item_id = prompt_text("Enter item ID to check out: ")
    if warehouse.check_out_item(item_id):
        print(f"Item '{item_id}' marked as checked out.")
    else:
        print(f"Item '{item_id}' is already checked out.")


def show_summary(warehouse):
    """Print warehouse counts and the supplier with the most items."""
    top_supplier = warehouse.top_client()
    print("\n--- Warehouse Summary ---")
    print(f"Total items recorded: {warehouse.total_items()}")
    print(f"Storage locations: {warehouse.storage_spaces()}")
    print(f"Top supplier ID: {top_supplier if top_supplier else 'None'}")


def print_menu():
    """Display the main menu options."""
    print("\n=== WareTrack Menu ===")
    print("1. Receive new item")
    print("2. View items by supplier")
    print("3. View expired items")
    print("4. View storage fees")
    print("5. Check out item")
    print("6. View warehouse summary")
    print("7. Save and exit")


def load_warehouse():
    """Create a warehouse and fill it from the CSV files."""
    warehouse = Warehouse()
    warehouse.suppliers = load_suppliers(SUPPLIERS_CSV)
    warehouse.locations = load_locations(LOCATIONS_CSV)
    warehouse.items = load_items(ITEMS_CSV)
    warehouse.link_items()
    return warehouse


def save_warehouse(warehouse):
    """Write the items, suppliers and locations back to their files."""
    save_items(ITEMS_CSV, warehouse.items)
    save_suppliers(SUPPLIERS_CSV, warehouse.suppliers)
    save_locations(LOCATIONS_CSV, warehouse.locations)


def run():
    """Run the main WareTrack interactive loop."""
    try:
        warehouse = load_warehouse()
    except (DoubleCountingError, ValueError, KeyError) as exc:
        print(f"Cannot start, please check the data files: {exc}")
        return

    while True:
        print_menu()
        choice = input("Choose an option (1-7): ").strip()

        try:
            if choice == "1":
                receive_item(warehouse)
            elif choice == "2":
                view_items_by_supplier(warehouse)
            elif choice == "3":
                view_expired_items(warehouse)
            elif choice == "4":
                view_fee_report(warehouse)
            elif choice == "5":
                check_out_item(warehouse)
            elif choice == "6":
                show_summary(warehouse)
            elif choice == "7":
                save_warehouse(warehouse)
                print(f"Saved {warehouse.total_items()} item(s). Goodbye.")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 7.")
        except (WareTrackError, ValueError) as exc:
            print(f"Error: {exc}")
        except OSError as exc:
            print(f"File error: {exc}")


if __name__ == "__main__":
    run()
