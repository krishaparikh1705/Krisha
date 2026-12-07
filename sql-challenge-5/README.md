# SQL Challenge 5 — Sample Supermarket Dataset

**Completed in SQL, using SQL (SQLite). No Python was used to solve
this challenge.** The tables were created and the ten questions were
answered in SQL; the CSVs were loaded with `load_data.sql`, which
uses sqlite3's own `.import` and SQL expressions only.

I built this in a bootcamp challenge using a retailer dataset from Kaggle
(sample supermarket data). The goal was to create 3 tables, define the data
types and the relationships between them, import the CSVs, and answer 10
questions in SQL. Everything here runs in SQLite, and I tested every query
against the loaded database.

## The dataset

- **Customers** — 793 customers: Customer_ID, Name, Segment, City, State, Region
- **Orders** — 3,929 orders: Order_ID, Order_Date, Ship_Date, Ship_Mode, Year_Order, Customer_ID
- **Sales** — 5,004 sale lines: Product_ID, Category, Sub_Category, Product_Name, Sales_Value, Quantity, Discount, Profit, Order_Code, Customer_ID
- Order dates run from 3 January 2019 to 30 June 2022.

## The 3 tables and how they link

- **Customers.Customer_ID** (TEXT, primary key) is the customer.
- **Orders.Customer_ID** references Customers — every order belongs to a customer.
- **Sales.Customer_ID** references Customers, and **Sales.Order_Code**
  references Orders.Order_ID — every sale line belongs to a customer and to
  an order.

`challenge5.sql` has the CREATE TABLE statements in the exact column order
from the instructions, then all 10 queries. `challenge5.db` is the loaded
SQLite database, `load_data.sql` is the SQL-only script that built it,
and `results/` has one CSV per query.

## Cleaning decisions (the data did not match the instructions exactly)

- **Dates:** Order_Date and Ship_Date are M/D/YYYY in the CSV
  (e.g. 6/19/2022), so I converted them to ISO YYYY-MM-DD (2022-06-19).
  Year_Order is only a year (e.g. 2022), so I kept it as the four-digit
  year. I checked: Year_Order agrees with the year of Order_Date on all
  3,929 orders.
- **Discount:** the CSV has values like "20.00%", so I stripped the "%" and
  stored the percent value (20.00% becomes 20.0). Averages in the results
  are therefore percentages — 36.05 means 36.05%.
- **Decimals vs. Integer in the instructions:** the instructions say
  Sales_Value, Quantity, Profit and Order_Code are Integer, but Profit has
  cents (e.g. 109.61), so I used REAL for Sales_Value and Profit, INTEGER
  for Quantity (every Quantity in the data is a whole number) and INTEGER
  for Order_Code. Discount stays DECIMAL(3,1) as instructed.
- **Encoding:** the files are latin-1, not UTF-8. Customer names like
  Roy Französisch, Resi Pölking and Anna Häberlin have accented letters,
  so reading the files as UTF-8 fails. The CSVs are converted to UTF-8
  with `iconv` before loading (see `load_data.sql`).
- **Names with apostrophes** (e.g. Sean O'Donnell) are handled by
  sqlite3's CSV import, which reads quoted fields correctly, not by
  pasting values into SQL strings.

## What I found checking the foreign keys (important)

The Customer_ID links are clean: 0 Orders and 0 Sales rows point to a
Customer_ID that is not in Customers.

But **Sales.Order_Code does not really match Orders.Order_ID**: 1,078 of
the 5,004 Sales rows (21.5%) have an Order_Code that is not an Order_ID in
Orders, and 3 orders have no sale line at all. Every Sales row has a
different Order_Code, but there are only 3,929 orders, so the two columns
cannot be a true one-to-one link in this dataset. The foreign key is still
declared in the DDL as instructed, but the load runs with foreign-key
enforcement off (SQLite's default), or those 1,078 rows would fail to load.

Because of this, **Query 6 joins Customers straight to Sales on
Customer_ID** (an INNER JOIN that keeps all 5,004 sale lines). Joining
Sales to Orders on Order_Code first would silently drop 1,078 rows and
understate every region's sales.

## Answers (one line each)

1. **Total Sales: $1,794,539.00**
2. **Total sales by Category:** Technology $634,593.00, Furniture $610,530.00, Office Supplies $549,416.00
3. **Maximum Sales Value $9,893.00, minimum $1.00**
4. **Total Profit by Category:** Technology $104,168.23, Office Supplies $84,919.76, Furniture $14,183.83 — Furniture sells a lot but makes the least profit
5. **Average Discount by Subcategory:** Binders is highest at 36.05% (full list in `results/q05_avg_discount_by_subcategory.csv`, overall average 15.41%)
5.1. **Top 3 Subcategories by discount:** Binders 36.05%, Machines 28.52%, Tables 25.15%
6. **Total Sales by Region:** West $612,324.00 is highest, then East $466,851.00, Central $408,207.00, South $307,157.00
7. **Order_ID 117121:** Office Supplies / Binders / GBC Ibimaster 500 Manual ProClick Binding System — $9,893.00, the biggest single sale in the data. I checked first: 117121 exists both as an Orders.Order_ID and as a Sales.Order_Code, for the same customer (AB-10105), so the join finds it.
8. **Subcategory that sells the most:** Chairs, $276,755.00
9. **Total orders by year:** 2019: 969, 2020: 1,038, 2021: 1,315, 2022: 607
10. **Top 10 Furniture customers (by Furniture sales):** #1 is Joe Elijah (JE-15715), Colorado, $5,671.00 — full top 10 in `results/q10_top10_furniture_customers.csv`

## How to reproduce (sqlite3 only, no Python)

```bash
# 1. Put the three source CSVs in data/ (not included):
#      data/Customers.csv, data/Orders.csv, data/Sales.csv
#    The source files are latin-1; convert them to UTF-8 first:
#      iconv -f latin1 -t utf-8 Customers.csv > data/Customers.csv
#      iconv -f latin1 -t utf-8 Orders.csv    > data/Orders.csv
#      iconv -f latin1 -t utf-8 Sales.csv     > data/Sales.csv
# 2. Rebuild the database from scratch:
sqlite3 challenge5.db < load_data.sql
```

Then run the ten queries in `challenge5.sql` against `challenge5.db`.
The query outputs are in `results/`, one CSV per query.

**History note:** an earlier Python loader (`load_data.py`, written by
Muse) used to do this load. It was replaced on Dec 5, 2026 by
`load_data.sql` and moved to `../verification-archive/sql-challenge-5/load_data.py`,
kept for reference only. Rebuilding with `load_data.sql` was verified
against the original database: identical row counts (793 Customers,
3,929 Orders, 5,004 Sales), identical data rows, and all ten queries
reproduce the `results/` CSVs exactly.

Author: Krisha Parikh, Toronto Metropolitan University,
BComm Economics and Management Science
