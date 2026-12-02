#!/usr/bin/env python3
"""Load the Challenge 5 CSVs into challenge5.db (SQLite).

Run from this folder:
    python3 load_data.py

It expects the three source CSVs in a data/ folder next to this script:
    data/Customers.csv, data/Orders.csv, data/Sales.csv
(Kaggle sample supermarket dataset — the CSVs are not committed here.)

What it does, and why:
  * Reads the files as latin-1, because Customers.csv has non-ASCII names
    (e.g. Roy Französisch, Resi Pölking, Anna Häberlin) that break a plain
    UTF-8 read.
  * Converts Order_Date and Ship_Date from M/D/YYYY to ISO YYYY-MM-DD.
  * Strips the "%" from Discount and stores the percent value
    ("20.00%" -> 20.0).
  * Loads with PRAGMA foreign_keys = OFF. The DDL declares Order_Code as a
    foreign key to Orders, but 1,078 of the 5,004 Sales rows have an
    Order_Code that does not exist in Orders, so those rows would fail to
    load with enforcement on. See README.md for the full integrity check.
"""
import csv
import os
import sqlite3
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
DB = os.path.join(HERE, 'challenge5.db')


def parse_date(s):
    return datetime.strptime(s.strip(), '%m/%d/%Y').date().isoformat()


def load(name):
    path = os.path.join(DATA, name)
    with open(path, encoding='latin-1', newline='') as f:
        return list(csv.DictReader(f))


def main():
    if os.path.exists(DB):
        os.remove(DB)
    cust = load('Customers.csv')
    ordr = load('Orders.csv')
    sales = load('Sales.csv')

    con = sqlite3.connect(DB)
    con.execute('PRAGMA foreign_keys = OFF')
    cur = con.cursor()
    ddl = open(os.path.join(HERE, 'challenge5.sql')).read()
    # Create only the tables (everything up to the QUERIES section).
    cur.executescript(ddl.split('-- 3. QUERIES')[0])
    for c in cust:
        cur.execute('INSERT INTO Customers VALUES (?,?,?,?,?,?)',
                    (c['Customer_ID'], c['Name'], c['Segment'],
                     c['City'], c['State'], c['Region']))
    for o in ordr:
        cur.execute('INSERT INTO Orders VALUES (?,?,?,?,?,?)',
                    (int(o['Order_ID']), parse_date(o['Order_Date']),
                     parse_date(o['Ship_Date']), o['Ship_Mode'],
                     o['Year_Order'], o['Customer_ID']))
    for s in sales:
        cur.execute('INSERT INTO Sales VALUES (?,?,?,?,?,?,?,?,?,?)',
                    (s['Product_ID'], s['Category'], s['Sub_Category'],
                     s['Product_Name'], float(s['Sales_Value']),
                     int(float(s['Quantity'])),
                     float(s['Discount'].rstrip('%')),
                     float(s['Profit']), int(s['Order_Code']),
                     s['Customer_ID']))
    con.commit()
    print('Loaded:', cur.execute(
        "SELECT (SELECT COUNT(*) FROM Customers),"
        " (SELECT COUNT(*) FROM Orders), (SELECT COUNT(*) FROM Sales)"
    ).fetchone(), '(Customers, Orders, Sales)')
    print('Sales.Order_Code not in Orders:',
          cur.execute("SELECT COUNT(*) FROM Sales WHERE Order_Code NOT IN"
                      " (SELECT Order_ID FROM Orders)").fetchone()[0])
    con.close()


if __name__ == '__main__':
    main()
