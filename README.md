# WareTrack

A Python command-line program for a warehouse. It records which supplier
brought each item, where it is stored and when it expires, and works out
how many free storage days are left and what storage fees are owed.

## Installation and running
Requires Python 3.10 or later. No extra packages are needed.
From the project folder, run this in the terminal:

    python main.py

## Example usage
Choose option 4 from the menu to see the storage fees. The figures depend
on today's date.

    python main.py
    Choose an option (1-7): 4

    Storage fees:
    - I1: fees applying for 10 day(s), fee owed 5.00
    - I2: fees applying for 6 day(s), fee owed 3.00
    - I3: fees applying for 5 day(s), fee owed 2.50

## Features
- Receive a new item (checks the supplier, location and available space)
- View all items brought in by a supplier
- View items that are past their expiry date
- View free storage days left and fees owed for each item
- Check out an item when it leaves the warehouse
- View a warehouse summary, including the top supplier
- Data is loaded from and saved to CSV files in the data folder

## Files
- main.py: the menu
- models.py: the Item, Supplier and StorageLocation classes
- storage.py: loading and saving the CSV files
- warehouse.py: the Warehouse manager class
- exceptions.py: custom error classes
- test_warehouse.py: unit tests (run with: python -m unittest -v)
- data/: sample CSV files