# Product Catalogue Scraper & ETL Pipeline

## Project Overview
An end-to-end automated data extraction and ETL pipeline built in Python to scrape multi-page product catalogs from `books.toscrape.com`, normalize and enrich the extracted fields using Pandas, and export a structured multi-sheet Excel report.

## Key Features & Engineering Highlights
- **Persistent HTTP Session (`requests.Session`):** Reuses a single TCP/TLS connection with custom headers and rate-limiting across pagination and product detail pages for faster, polite scraping.
- **Defensive HTML & Regex Parsing:** Uses `BeautifulSoup4` alongside regular expressions (`re`) and guard clauses to safely extract prices, taxes, star ratings, categories, and stock counts without failing on missing tags or unexpected text formats.
- **Automated ETL & KPI Aggregation:** Computes tax-inclusive pricing (`Total_Price`) and total inventory valuation (`Storage_Value`), then aggregates metrics by genre (`Book_Count`, `Avg_Total_Price`, `Total_Storage_Value`).
- **Multi-Sheet Excel Reporting:** Generates a formatted `.xlsx` workbook via `OpenPyXL`.

## Tech Stack
- **Python 3.10+** (Type hints, `re`, `time`, `urllib.parse`)
- **Requests** – HTTP connection pooling and error handling
- **BeautifulSoup4** – HTML DOM navigation and parsing
- **Pandas** – Data cleaning, feature engineering, and group-by aggregations
- **OpenPyXL** – Multi-sheet Excel export

## Project Structure
The pipeline in `scraper.py` is modularized into dedicated parsing and ETL functions:
1. **`extract_url`** – Iterates through catalog pages and resolves relative product links via `urljoin`.
2. **`extract_book_details`** – Scrapes individual product pages using defensive helper functions (`get_table_cell_text`, `parse_float_from_text`, `parse_int_from_text`, `extract_rating`, `extract_genre`).
3. **`clean_data_frame`** – Calculates `Total_Price` and `Storage_Value` with rounded numeric precision.
4. **`group_data_frame`** – Produces category-level summary metrics grouped by `Genre`.
5. **`export_data_frame`** – Sorts products by inventory value and exports the final workbook.

## Installation & Setup
1. Clone the repository:
   ```bash
   git clone [https://github.com/fmastrotto/ecommerce-catalog-scraper.git](https://github.com/fmastrotto/ecommerce-catalog-scraper.git)
   cd ecommerce-catalog-scraper
   pip install -r requirements.txt

## Usage
Run the main Python script:
```bash
python scraper.py
```

The input retrieves and processes data from the website and exports the result into an excel workbook

## Output
The final output is the file 'Full_Catalogue.xlsx' which containes:
    1. Full_Catalogue: Complete product dataset sorted by Storage_Value in descending order.
    2. Category_Summary: Aggregated KPI breakdown grouped by product genre.

## Author
Developed by Filippo Mastrotto as a Python Data Science Project.


