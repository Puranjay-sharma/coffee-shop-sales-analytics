# Data Dictionary — Coffee Shop Sales Star Schema

**Source:** Maven Roasters Multi-Location POS Export via [Kaggle (`ahmedabbas757/coffee-sales`)](https://www.kaggle.com/datasets/ahmedabbas757/coffee-sales) (`Jan 1, 2023 – Jun 30, 2023`, 149,116 line items)  
**Grain of Fact Table:** One row per POS line item (`transaction_id`)

---

## 1. `fact_transactions` (`output/fact_transactions.csv`)

| Column Name | Data Type | Key | Description | Example Values |
| :--- | :--- | :--- | :--- | :--- |
| `transaction_id` | INT | PRIMARY KEY | Unique sequential POS line-item identifier | `1`, `2`, `149456` |
| `transaction_date` | DATE | - | Calendar date of purchase (`YYYY-MM-DD`) | `2023-01-01`, `2023-06-30` |
| `date_key` | VARCHAR(10) | FOREIGN KEY | Links to `dim_date[date_key]` | `2023-01-01` |
| `transaction_time` | TIME | - | Time of transaction (`HH:MM:SS`) | `07:06:11` |
| `transaction_hour` | INT | - | Hour extracted from `transaction_time` (`6` to `20`) | `8`, `14`, `19` |
| `daypart` | VARCHAR(30) | - | Operational shift bucket (`Morning Rush (06-10)`, `Midday (11-14)`, `Afternoon (15-17)`, `Evening (18-20)`) | `Morning Rush (06-10)` |
| `store_id` | INT | FOREIGN KEY | References `dim_stores[store_id]` | `3`, `5`, `8` |
| `product_id` | INT | FOREIGN KEY | References `dim_products[product_id]` | `32`, `57`, `59` |
| `transaction_qty` | INT | - | Units purchased in that line item (`1` to `8`) | `1`, `2` |
| `unit_price` | DECIMAL(10,2) | - | Selling price per unit in USD | `3.00`, `4.75` |
| `revenue` | DECIMAL(10,2) | - | Derived gross line revenue (`transaction_qty * unit_price`) | `6.00`, `9.50` |

---

## 2. `dim_date` (`output/dim_date.csv`)

| Column Name | Data Type | Key | Description | Example Values |
| :--- | :--- | :--- | :--- | :--- |
| `date` | DATE | UNIQUE | Continuous daily calendar key (`181` days) | `2023-01-01` |
| `date_key` | VARCHAR(10) | PRIMARY KEY | String join key (`YYYY-MM-DD`) | `2023-01-01` |
| `year` | INT | - | Calendar year | `2023` |
| `quarter` | VARCHAR(2) | - | Calendar quarter | `Q1`, `Q2` |
| `month_num` | INT | - | Month number (`1`–`6`) for chronological sorting | `1`, `2`, `6` |
| `month_name` | VARCHAR(3) | - | Short month label | `Jan`, `Feb`, `Jun` |
| `year_month` | VARCHAR(7) | - | Year-month key for grouping | `2023-01` |
| `day_of_week` | VARCHAR(10) | - | Full weekday name | `Monday`, `Sunday` |
| `day_num` | INT | - | ISO weekday (`1`=Mon .. `7`=Sun) for sorting | `1`, `7` |
| `is_weekend` | BOOLEAN | - | `True` for Saturday/Sunday, else `False` | `True`, `False` |

---

## 3. `dim_stores` (`output/dim_stores.csv`)

| Column Name | Data Type | Key | Description | Example Values |
| :--- | :--- | :--- | :--- | :--- |
| `store_id` | INT | PRIMARY KEY | Unique store identifier | `3`, `5`, `8` |
| `store_location` | VARCHAR(50) | - | NYC neighborhood store name | `Astoria`, `Lower Manhattan`, `Hell's Kitchen` |

---

## 4. `dim_products` (`output/dim_products.csv`)

| Column Name | Data Type | Key | Description | Example Values |
| :--- | :--- | :--- | :--- | :--- |
| `product_id` | INT | PRIMARY KEY | Unique SKU identifier (`80` products) | `32`, `57` |
| `product_category` | VARCHAR(40) | - | High-level menu/retail group (`9` categories) | `Coffee`, `Tea`, `Bakery` |
| `product_type` | VARCHAR(60) | - | Mid-level product sub-group (`29` types) | `Gourmet brewed coffee`, `Brewed Chai tea` |
| `product_detail` | VARCHAR(80) | - | Specific SKU name and size | `Ethiopia Rg`, `Dark chocolate Lg` |
| `catalog_unit_price` | DECIMAL(10,2) | - | Median unit price in USD | `3.00`, `4.50` |
