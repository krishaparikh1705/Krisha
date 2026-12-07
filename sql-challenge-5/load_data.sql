-- ============================================================================
-- LOAD_DATA.SQL — SQL-only loader for SQL Challenge 5 (Sample Supermarket)
-- Krisha Parikh
--
-- This is the ONLY loader for this challenge. No Python is used anywhere
-- in it: the three source CSVs are imported with sqlite3's own .import,
-- and every cleaning step (date reformatting, Discount "%" stripping,
-- type casts) is done with SQL expressions below.
--
-- HOW TO REBUILD challenge5.db FROM SCRATCH
--   1. Put the three source CSVs in a data/ folder next to this script:
--        data/Customers.csv, data/Orders.csv, data/Sales.csv
--      (Kaggle sample supermarket dataset — the CSVs are not committed.)
--   2. The source files are latin-1 encoded. sqlite3 expects UTF-8, so
--      convert them first if your copies are still latin-1:
--        iconv -f latin1 -t utf-8 Customers.csv > data/Customers.csv
--        iconv -f latin1 -t utf-8 Orders.csv    > data/Orders.csv
--        iconv -f latin1 -t utf-8 Sales.csv     > data/Sales.csv
--      (Customer names such as Roy Französisch, Resi Pölking and
--      Anna Häberlin have accented letters that break a plain UTF-8 read.)
--   3. Run, from this folder:
--        sqlite3 challenge5.db < load_data.sql
--      (If challenge5.db already exists it is rebuilt from scratch:
--      the DROP TABLE statements below clear the old tables first.)
--   4. Run the ten queries in challenge5.sql against challenge5.db.
--      Their outputs are in results/, one CSV per query.
--
-- WHAT THE SQL BELOW DOES, AND WHY
--   * Imports each CSV into a staging table (Stg_Customers / Stg_Orders /
--     Stg_Sales) whose columns are all TEXT, exactly as the files are.
--   * Converts Order_Date and Ship_Date from M/D/YYYY (e.g. 6/19/2022) to
--     ISO YYYY-MM-DD (2022-06-19) with substr/instr/printf expressions.
--     Year_Order is a year only, so it is kept as the four-digit year.
--     Checked: Year_Order agrees with the year of Order_Date on all
--     3,929 orders.
--   * Strips the "%" from Discount and stores the percent value
--     ("20.00%" -> 20.0). Averages are therefore percentages:
--     36.05 means 36.05%.
--   * Loads with PRAGMA foreign_keys = OFF. The DDL declares Order_Code
--     as a foreign key to Orders, but 1,078 of the 5,004 Sales rows have
--     an Order_Code that does not exist in Orders, so those rows would
--     fail to load with enforcement on. See README.md for the full
--     integrity check. The Customer_ID links are clean: 0 missing in
--     Orders and 0 missing in Sales.
--   * Drops the staging tables when the load is done, so the finished
--     database holds only Customers, Orders and Sales.
--
-- VERIFIED (rebuilt from scratch with this script, sqlite3 only):
--   793 Customers, 3,929 Orders, 5,004 Sales; Order_Date range
--   2019-01-03 to 2022-06-30; 1,078 Sales.Order_Code values not in
--   Orders; all ten queries reproduce the results/ CSVs exactly.
--
-- HISTORY NOTE
--   An earlier Python loader (load_data.py, written by Muse) did this
--   same job. It has been replaced by this SQL script and moved to
--   ../../verification-archive/sql-challenge-5/load_data.py, kept for
--   reference only. It is not part of the challenge solution.
-- ============================================================================

PRAGMA foreign_keys = OFF;

-- ----------------------------------------------------------------------------
-- 1. CREATE TABLES (columns in the exact order given in the instructions)
-- ----------------------------------------------------------------------------

DROP TABLE IF EXISTS Sales;
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS Customers;
DROP TABLE IF EXISTS Stg_Sales;
DROP TABLE IF EXISTS Stg_Orders;
DROP TABLE IF EXISTS Stg_Customers;

CREATE TABLE Customers (
    Customer_ID TEXT PRIMARY KEY,
    Name TEXT,
    Segment TEXT,
    City TEXT,
    State TEXT,
    Region TEXT
);

CREATE TABLE Orders (
    Order_ID INTEGER PRIMARY KEY NOT NULL,
    Order_Date DATE,
    Ship_Date DATE,
    Ship_Mode TEXT,
    Year_Order DATE,
    Customer_ID TEXT REFERENCES Customers (Customer_ID)
);

CREATE TABLE Sales (
    Product_ID TEXT,
    Category TEXT,
    Sub_Category TEXT,
    Product_Name TEXT,
    Sales_Value REAL,
    Quantity INTEGER,
    Discount DECIMAL(3,1),
    Profit REAL,
    Order_Code INTEGER REFERENCES Orders (Order_ID),
    Customer_ID TEXT REFERENCES Customers (Customer_ID)
);

-- ----------------------------------------------------------------------------
-- 2. STAGING TABLES — every column TEXT, exactly as the CSV files are
-- ----------------------------------------------------------------------------

CREATE TABLE Stg_Customers (
    Customer_ID TEXT, Name TEXT, Segment TEXT,
    City TEXT, State TEXT, Region TEXT
);

CREATE TABLE Stg_Orders (
    Order_ID TEXT, Order_Date TEXT, Ship_Date TEXT,
    Ship_Mode TEXT, Year_Order TEXT, Customer_ID TEXT
);

CREATE TABLE Stg_Sales (
    Product_ID TEXT, Category TEXT, Sub_Category TEXT, Product_Name TEXT,
    Sales_Value TEXT, Quantity TEXT, Discount TEXT, Profit TEXT,
    Order_Code TEXT, Customer_ID TEXT
);

.mode csv
.import --skip 1 data/Customers.csv Stg_Customers
.import --skip 1 data/Orders.csv Stg_Orders
.import --skip 1 data/Sales.csv Stg_Sales

-- ----------------------------------------------------------------------------
-- 3. LOAD THE REAL TABLES FROM STAGING, WITH SQL-ONLY CLEANING
-- ----------------------------------------------------------------------------

INSERT INTO Customers
SELECT * FROM Stg_Customers;

-- M/D/YYYY to YYYY-MM-DD, done in SQL.
-- year is the last 4 characters, month is before the first slash,
-- day is between the two slashes.
INSERT INTO Orders
SELECT
    CAST(Order_ID AS INTEGER),
    substr(Order_Date, -4) || '-' ||
        printf('%02d', CAST(substr(Order_Date, 1, instr(Order_Date, '/') - 1) AS INTEGER)) || '-' ||
        printf('%02d', CAST(substr(substr(Order_Date, instr(Order_Date, '/') + 1), 1,
            instr(substr(Order_Date, instr(Order_Date, '/') + 1), '/') - 1) AS INTEGER)),
    substr(Ship_Date, -4) || '-' ||
        printf('%02d', CAST(substr(Ship_Date, 1, instr(Ship_Date, '/') - 1) AS INTEGER)) || '-' ||
        printf('%02d', CAST(substr(substr(Ship_Date, instr(Ship_Date, '/') + 1), 1,
            instr(substr(Ship_Date, instr(Ship_Date, '/') + 1), '/') - 1) AS INTEGER)),
    Ship_Mode,
    Year_Order,
    Customer_ID
FROM Stg_Orders;

INSERT INTO Sales
SELECT
    Product_ID,
    Category,
    Sub_Category,
    Product_Name,
    CAST(Sales_Value AS REAL),
    CAST(Quantity AS INTEGER),
    CAST(REPLACE(Discount, '%', '') AS REAL),
    CAST(Profit AS REAL),
    CAST(Order_Code AS INTEGER),
    Customer_ID
FROM Stg_Sales;

-- ----------------------------------------------------------------------------
-- 4. DROP THE STAGING TABLES — the finished database holds only the 3 tables
-- ----------------------------------------------------------------------------

DROP TABLE Stg_Customers;
DROP TABLE Stg_Orders;
DROP TABLE Stg_Sales;

-- ----------------------------------------------------------------------------
-- 5. VERIFICATION — these should print 793 / 3929 / 5004, then 1078, 0, 0
-- ----------------------------------------------------------------------------

SELECT 'Customers', COUNT(*) FROM Customers;
SELECT 'Orders', COUNT(*) FROM Orders;
SELECT 'Sales', COUNT(*) FROM Sales;
SELECT 'Sales.Order_Code not in Orders', COUNT(*) FROM Sales
WHERE Order_Code NOT IN (SELECT Order_ID FROM Orders);
SELECT 'Orders.Customer_ID not in Customers', COUNT(*) FROM Orders
WHERE Customer_ID NOT IN (SELECT Customer_ID FROM Customers);
SELECT 'Sales.Customer_ID not in Customers', COUNT(*) FROM Sales
WHERE Customer_ID NOT IN (SELECT Customer_ID FROM Customers);
