-- ============================================================================
-- SQL CHALLENGE 5 — Sample Supermarket (Retailer) Dataset
-- Krisha Parikh
-- Source: https://www.kaggle.com/datasets/bravehart101/sample-supermarket-dataset
--
-- HOW TO USE
--   The tables below were created and loaded in SQLite (challenge5.db).
--   The CSV import was done with load_data.sql (sqlite3 .import into
--   staging tables, then SQL expressions convert dates M/D/YYYY to
--   ISO YYYY-MM-DD and Discount "20.00%" to 20.0; files read as UTF-8
--   after an iconv latin-1 to UTF-8 conversion — see load_data.sql).
--
-- IMPORTANT — FOREIGN KEY NOTE
--   The foreign keys are declared exactly as the instructions ask, but
--   1,078 of the 5,004 Sales rows have an Order_Code that does NOT exist in
--   Orders.Order_ID (checked, see README.md). If you turn on
--   PRAGMA foreign_keys = ON before loading, those 1,078 rows fail to load.
--   So the load runs with foreign_keys OFF (SQLite's default). The
--   Customer_ID links are clean: 0 missing in Orders and 0 missing in Sales.
--   Because of this, Query 6 joins Customers straight to Sales on
--   Customer_ID (an INNER JOIN that keeps all 5,004 sales rows). Joining
--   Sales -> Orders on Order_Code would silently drop 1,078 rows.
--
-- TYPE NOTES (where the instructions and the real data disagree)
--   * Sales_Value and Profit are REAL, not INTEGER: Profit has cents
--     (e.g. 109.61). Sales_Value is all whole dollars in this data, but it
--     is money, so REAL keeps it safe.
--   * Quantity is INTEGER: every Quantity in the CSV is a whole number.
--   * Discount is DECIMAL(3,1) as instructed, stored as the percent value:
--     "20.00%" -> 20.0 (not the fraction 0.20). SQLite stores DECIMAL as
--     NUMERIC, so 20.0, 0.0 and 80.0 are exact. Averages below therefore
--     read as percentages (e.g. 36.05 means 36.05%).
--   * Year_Order is a year only in the CSV (e.g. 2022), so it is stored as
--     the four-digit year. Order_Date holds the full date, and it agrees
--     with Year_Order for all 3,929 orders (checked).
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. CREATE TABLES (columns in the exact order given in the instructions)
-- ----------------------------------------------------------------------------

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
-- 3. QUERIES
-- ----------------------------------------------------------------------------

-- Query 1: Total Sales
-- Answer: $1,794,539.00
SELECT ROUND(SUM(Sales_Value), 2) AS total_sales
FROM Sales;

-- Query 2: Total sales for each Category
-- Answer: Technology $634,593.00, Furniture $610,530.00,
--         Office Supplies $549,416.00
SELECT Category,
       ROUND(SUM(Sales_Value), 2) AS total_sales
FROM Sales
GROUP BY Category
ORDER BY total_sales DESC;

-- Query 3: Maximum and minimum Sales Value
-- Answer: maximum $9,893.00, minimum $1.00
SELECT MAX(Sales_Value) AS max_sales_value,
       MIN(Sales_Value) AS min_sales_value
FROM Sales;

-- Query 4: Total Profit for each Category
-- Answer: Technology $104,168.23, Office Supplies $84,919.76,
--         Furniture $14,183.83
SELECT Category,
       ROUND(SUM(Profit), 2) AS total_profit
FROM Sales
GROUP BY Category
ORDER BY total_profit DESC;

-- Query 5: Average Discount for each Subcategory
-- Discount is stored as a percent value, so these averages are percentages.
SELECT Sub_Category,
       ROUND(AVG(Discount), 2) AS avg_discount_pct
FROM Sales
GROUP BY Sub_Category
ORDER BY avg_discount_pct DESC;

-- Query 5.1: Top 3 Subcategories with the highest discount values
-- Answer: Binders 36.05%, Machines 28.52%, Tables 25.15%
SELECT Sub_Category,
       ROUND(AVG(Discount), 2) AS avg_discount_pct
FROM Sales
GROUP BY Sub_Category
ORDER BY avg_discount_pct DESC
LIMIT 3;

-- Query 6: All Regions and their Total Sales — which region has higher sales?
-- INNER JOIN, Customers joined straight to Sales on Customer_ID.
-- Answer: West $612,324.00 is highest, then East $466,851.00,
--         Central $408,207.00, South $307,157.00.
-- NOTE: this join keeps all 5,004 sales rows because every Sales
-- Customer_ID exists in Customers. Joining Sales -> Orders on Order_Code
-- instead would drop 1,078 rows (see the foreign-key note at the top).
SELECT c.Region,
       ROUND(SUM(s.Sales_Value), 2) AS total_sales
FROM Customers c
INNER JOIN Sales s ON s.Customer_ID = c.Customer_ID
GROUP BY c.Region
ORDER BY total_sales DESC;

-- Query 7: Category, Subcategory and Product name under Order_ID 117121
-- Checked first: 117121 exists BOTH as Orders.Order_ID and as a
-- Sales.Order_Code, for the same customer (AB-10105), so the INNER JOIN
-- below finds it. Answer: Office Supplies / Binders /
-- "GBC Ibimaster 500 Manual ProClick Binding System" ($9,893.00 — also the
-- highest single Sales_Value in the whole dataset).
SELECT s.Category,
       s.Sub_Category,
       s.Product_Name
FROM Sales s
INNER JOIN Orders o ON s.Order_Code = o.Order_ID
WHERE o.Order_ID = 117121;

-- Query 8: Subcategory that sells the most
-- Answer: Chairs, $276,755.00
SELECT Sub_Category,
       ROUND(SUM(Sales_Value), 2) AS total_sales
FROM Sales
GROUP BY Sub_Category
ORDER BY total_sales DESC
LIMIT 1;

-- Query 9: Total number of orders by year
-- Answer: 2019: 969, 2020: 1,038, 2021: 1,315, 2022: 607 (3,929 in total).
-- Year is taken from Order_Date; Year_Order agrees with it on every row.
SELECT strftime('%Y', Order_Date) AS order_year,
       COUNT(*) AS total_orders
FROM Orders
GROUP BY order_year
ORDER BY order_year;

-- Query 10: Top 10 Customers who purchased more Furniture
-- (include Customer_ID and the state where they reside)
-- "Purchased more" is read as the highest total Furniture sales value.
-- Answer: #1 is JE-15715, Joe Elijah, Colorado, $5,671.00.
SELECT s.Customer_ID,
       c.Name,
       c.State,
       ROUND(SUM(s.Sales_Value), 2) AS furniture_sales,
       COUNT(*) AS furniture_lines
FROM Sales s
INNER JOIN Customers c ON s.Customer_ID = c.Customer_ID
WHERE s.Category = 'Furniture'
GROUP BY s.Customer_ID, c.Name, c.State
ORDER BY furniture_sales DESC
LIMIT 10;
