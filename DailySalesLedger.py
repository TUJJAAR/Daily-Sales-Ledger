import pyodbc
from datetime import datetime
import csv
import os

# Connect to the sales database
# NOTE: This expects DailySalesLedger.accdb to sit in the same folder as this script.
# If yours is elsewhere, just replace DB_PATH with the full path to your .accdb file.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DailySalesLedger.accdb")

print("Connecting to your sales database...")
try:
    conn = pyodbc.connect(
        fr"Driver={{Microsoft Access Driver (*.mdb, *.accdb)}};DBQ={DB_PATH};"
    )
    cursor = conn.cursor()
    print("Connected to database successfully!")
    print()
except pyodbc.Error as e:
    print("Sorry, could not connect to the database:", e)
    exit()


# Functions

def add_record():
    """Add a new sales record"""
    print("Adding a new sales record...")
    try:
        date_input = input("Enter sale date (YYYY-MM-DD) or press Enter for today: ")
        if not date_input.strip():
            date_input = datetime.now().strftime("%Y-%m-%d")

        item_name = input("Enter item name: ")
        sales_id = input("Enter sales ID: ")

        quantity = int(input("Enter quantity: "))
        unit_price = float(input("Enter unit price: "))

        payment_method = input("Enter payment method (Cash/Card/Other): ")

        # Add to database
        cursor.execute("""
            INSERT INTO Sales_Record (SalesID, SalesDate, ItemName, Quantity, UnitPrice, PaymentMethod)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (sales_id, date_input, item_name, quantity, unit_price, payment_method))
        conn.commit()
        print("Sales record added successfully!")
        print()

    except ValueError:
        print("Please check your input. Quantity and price should be numbers.")
        print()
    except pyodbc.Error as e:
        print("Database error:", e)
        print()


def view_records():
    """View all sales records"""
    print("Loading all sales records...")
    try:
        cursor.execute("SELECT * FROM Sales_Record")
        all_records = cursor.fetchall()

        if not all_records:
            print("No sales records found yet.")
            print()
            return

        print("\nAll Sales Records:")
        print("-" * 85)
        print("{:<8} {:<12} {:<15} {:<8} {:<10} {:<10} {:<12}".format(
            "SalesID", "Date", "Item", "Qty", "Price", "Method", "Total"))
        print("-" * 85)

        for record in all_records:
            record_id = record[0]
            record_date = record[1].strftime("%Y-%m-%d") if record[1] else "N/A"
            item = record[2] or "N/A"
            quantity = record[3] or 0
            price = float(record[4] or 0)
            method = record[5] or "N/A"
            total = float(record[6] or 0)

            print("{:<8} {:<12} {:<15} {:<8} {:<10.2f} {:<10} {:<12.2f}".format(
                record_id, record_date, item, quantity, price, method, total))

        print("-" * 85)
        print()

    except pyodbc.Error as e:
        print("Could not load records:", e)
        print()


def update_record():
    """Update an existing sales record"""
    print("Updating a sales record...")
    try:
        sales_id = input("Enter the Sales ID you want to update: ")

        # Check if record exists
        cursor.execute("SELECT * FROM Sales_Record WHERE SalesID = ?", (sales_id,))
        record = cursor.fetchone()

        if not record:
            print("No record found with that Sales ID.")
            print()
            return

        # Show current details
        print("\nCurrent record details:")
        print("Sales ID:", record[0])
        print("Date:", record[1].strftime("%Y-%m-%d") if record[1] else "N/A")
        print("Item:", record[2])
        print("Quantity:", record[3])
        print("Unit Price:", record[4])
        print("Payment Method:", record[5])
        print("Total Amount:", record[6])

        # Ask what to update
        print("\nWhat would you like to change?")
        print("1. Update Date")
        print("2. Update Quantity")
        print("3. Update Unit Price")
        print("4. Update Payment Method")
        print("5. Cancel - go back to main menu")

        user_choice = input("Please choose an option (1-5): ").strip()

        if user_choice == "1":
            new_date = input("Enter new date (YYYY-MM-DD) or press Enter for today: ")
            if not new_date.strip():
                new_date = datetime.now().strftime("%Y-%m-%d")

            cursor.execute("UPDATE Sales_Record SET SalesDate=? WHERE SalesID=?", (new_date, sales_id))
            conn.commit()
            print("Date updated successfully!")

        elif user_choice == "2":
            try:
                new_quantity = int(input("Enter new quantity: "))
                cursor.execute("UPDATE Sales_Record SET Quantity=? WHERE SalesID=?", (new_quantity, sales_id))
                conn.commit()
                print("Quantity updated successfully! Total amount was recalculated automatically.")
            except ValueError:
                print("Please enter a valid number for quantity.")

        elif user_choice == "3":
            try:
                new_price = float(input("Enter new unit price: "))
                cursor.execute("UPDATE Sales_Record SET UnitPrice=? WHERE SalesID=?", (new_price, sales_id))
                conn.commit()
                print("Unit price updated successfully! Total amount was recalculated automatically.")
            except ValueError:
                print("Please enter a valid number for price.")

        elif user_choice == "4":
            new_method = input("Enter new payment method (Cash/Card/Other): ")
            cursor.execute("UPDATE Sales_Record SET PaymentMethod=? WHERE SalesID=?", (new_method, sales_id))
            conn.commit()
            print("Payment method updated successfully!")

        elif user_choice == "5":
            print("Update cancelled.")

        else:
            print("Invalid choice. Please select from 1 to 5.")

        print()

    except pyodbc.Error as e:
        print("Database error:", e)
        print()


def delete_record():
    """Delete a sales record"""
    print("Deleting a sales record...")
    try:
        sales_id = input("Enter the Sales ID you want to delete: ")

        # Check if record exists first
        cursor.execute("SELECT * FROM Sales_Record WHERE SalesID = ?", (sales_id,))
        if not cursor.fetchone():
            print("No record found with that Sales ID.")
            print()
            return

        cursor.execute("DELETE FROM Sales_Record WHERE SalesID=?", (sales_id,))
        conn.commit()
        print("Sales record deleted successfully!")
        print()

    except pyodbc.Error as e:
        print("Database error:", e)
        print()


def search_records():
    """Search for sales records by item name"""
    print("Searching sales records...")
    try:
        search_item = input("Enter item name to search for: ").strip()
        if not search_item:
            print("Please enter an item name to search.")
            print()
            return

        cursor.execute("SELECT * FROM Sales_Record WHERE ItemName LIKE ? ORDER BY SalesDate DESC",
                       (f"%{search_item}%",))
        found_records = cursor.fetchall()

        if not found_records:
            print(f"No records found for '{search_item}'.")
            print()
            return

        print(f"\nSearch results for '{search_item}':")
        print("-" * 85)
        print("{:<8} {:<12} {:<15} {:<8} {:<10} {:<10} {:<12}".format(
            "SalesID", "Date", "Item", "Qty", "Price", "Method", "Total"))
        print("-" * 85)

        for record in found_records:
            record_id = record[0]
            record_date = record[1].strftime("%Y-%m-%d") if record[1] else "N/A"
            item = record[2] or "N/A"
            quantity = record[3] or 0
            price = float(record[4] or 0)
            method = record[5] or "N/A"
            total = float(record[6] or 0)

            print("{:<8} {:<12} {:<15} {:<8} {:<10.2f} {:<10} {:<12.2f}".format(
                record_id, record_date, item, quantity, price, method, total))

        print("-" * 85)
        print(f"Found {len(found_records)} record(s)")
        print()

    except pyodbc.Error as e:
        print("Search error:", e)
        print()


def export_to_csv():
    """Export sales data to CSV file"""
    print("Exporting data to CSV file...")
    try:
        cursor.execute("SELECT * FROM Sales_Record")
        all_records = cursor.fetchall()
        column_names = [column[0] for column in cursor.description]

        # Create filename with timestamp
        filename = f"sales_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        # Write to CSV file
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(column_names)
            for record in all_records:
                # Convert dates to string format
                converted_record = list(record)
                if isinstance(converted_record[1], datetime):
                    converted_record[1] = converted_record[1].strftime("%Y-%m-%d")
                writer.writerow(converted_record)

        print(f"Data exported successfully to '{filename}'")
        print(f"Total records exported: {len(all_records)}")
        print("You can now open this file in Excel")
        print()

    except Exception as e:
        print("Export failed:", e)
        print()


# Main program
print("Welcome to Daily Sales Ledger")
print("This program helps you manage your sales records")
print()

while True:
    print("Please choose an option:")
    print("1. Add New Sales Record")
    print("2. View All Sales Records")
    print("3. Update Existing Record")
    print("4. Delete Sales Record")
    print("5. Search Records by Item")
    print("6. Export Data to CSV")
    print("7. Exit Program")
    print("-" * 40)

    choice = input("Enter your choice (1-7): ").strip()

    if choice == "1":
        add_record()
    elif choice == "2":
        view_records()
    elif choice == "3":
        update_record()
    elif choice == "4":
        delete_record()
    elif choice == "5":
        search_records()
    elif choice == "6":
        export_to_csv()
    elif choice == "7":
        print("Thank you for using Daily Sales Ledger. Goodbye!")
        break
    else:
        print("Invalid choice. Please enter a number from 1 to 7.")
        print()

# Clean up
cursor.close()
conn.close()