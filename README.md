# Product Catalogue Analysis
## Project overview
The project focuses on retrieving data from the books.toscrape.com website and organizing them into an xlsx file using Python, Pandas and BeautifulSoup.

## Objectives
The main objectives of this project are:
    1. Retrieving data from the website
    2. Cleaning data
    3. Organizing data into a clear and easy to read excel file
    4. Retrieve useful insights such as storage value, book availability and more
    5. Group and sort data by genre

## Libraries
The project uses the following libreries:
    1. Python - Main programming language
    2. Pandas - Data manipulation and analysis
    3. BeautifulSoup - Website data retriever
    4. OpenPyXL - Excel file generation and management
    5. Requests - Manages requests to website
    6. Time - Delays each request to avoid overloading the website
    7. UrlJoin - Url management

## Project Structure
The project is divided into the following functions:
    1. extractUrl - Retrieves the URLs of each book and collects them into a list
    2. extractBookDetails - Retrieves each book's details
    3. cleanDataFrame - Converts raw data into usable and easy to read information
    4. groupDataFrame - Creates a separate dataframe with Total price and storage value for each book genre
    5. exportDataFrame - Exports the final xlsx file

## Installation and setup
Install dependencies: 
pip install pandas openpyxl requests beautifulsoup4

## Usage
Run the main Python script:
python scraper.py

The input retrieves and processes data from the website and exports the result into an excel workbook

## Output
The final output is the file 'Full_Catalogue.xlsx' which containes:
    1. First_Page: The full dataframe with every book from each page, sorted by storage value in descending order
    2. Second_Page: Aggregated analytical summary grouped by product genre

## Author
Developed by Filippo Mastrotto as a Python Data Science Project.


