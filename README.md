# Daily Sales Ledger

A command-line sales record management system built in Python, connecting to a Microsoft Access database backend.

## Features
- ➕ **Add** new sales records (date, item, quantity, unit price, payment method)
- 📋 **View** all sales records in a clean tabular format
- ✏️ **Update** existing records (date, quantity, price, or payment method) with automatic total recalculation
- ❌ **Delete** records by Sales ID
- 🔍 **Search** records by item name
- 📤 **Export** all data to CSV for use in Excel

## Tech Stack
- **Python 3** — core application logic
- **pyodbc** — connects Python to the MS Access database
- **MS Access (.accdb)** — data storage backend
- **csv** — data export

## How It Works
The program connects to a local `.accdb` database file and presents a simple numbered menu in the terminal. Each option maps to a function that runs the corresponding SQL query (INSERT, SELECT, UPDATE, DELETE) against the `Sales_Record` table.

## Setup
1. Install dependencies:
   ```
   pip install pyodbc
   ```
2. Make sure the **Microsoft Access Database Engine** driver is installed on your machine (required for `.accdb` connections on Windows).
3. Place `DailySalesLedger.accdb` in the same folder as `DailySalesLedger.py` (or update `DB_PATH` in the script to point to your file).
4. Run the script:
   ```
   python DailySalesLedger.py
   ```

## Database Schema
The `Sales_Record` table includes:
| Column | Type |
|---|---|
| SalesID | Text |
| SalesDate | Date |
| ItemName | Text |
| Quantity | Number |
| UnitPrice | Currency |
| PaymentMethod | Text |
| TotalAmount | Calculated |

## Project Background
This was built as a small business tool to digitize and streamline daily sales tracking, replacing manual paper ledgers with a searchable, exportable digital system.

## Author
Built by Muhammad Abdullah Tariq.
