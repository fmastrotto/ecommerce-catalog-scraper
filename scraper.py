import pandas as pd
from bs4 import BeautifulSoup
import requests
import time
from urllib.parse import urljoin
import re

star_rating = {'One':1, 'Two':2, 'Three':3, 'Four':4, 'Five':5}

def get_table_cell_text(table: BeautifulSoup | None, header_label: str) -> str | None:
    if not table:
        return None
    th = table.find('th', string =header_label)
    if not th:
        return None
    td = th.find_next_sibling('td')
    return td.get_text(strip=True) if td else None

def parse_float_from_text(text: str | None, default: float = 0.0) -> float:
    if not text:
        return default
    match = re.search(r"\d+(?:\.\d+)?", text.replace(",", ""))
    return float(match.group()) if match else default

def parse_int_from_text(text: str | None, default: int = 0) -> int:
    if not text:
        return default
    match = re.search(r"\d+", text)
    return int(match.group()) if match else default

def extract_rating(soup: BeautifulSoup) -> int:
    p_tag = soup.find('p', class_='star-rating')
    if not p_tag:
        return 0
    for css_class in p_tag.get('class', []):
        if css_class in star_rating:
            return star_rating[css_class]
    return 0

def extract_genre(soup: BeautifulSoup) -> str:
    breadcrumb = soup.find('ul', class_='breadcrumb')
    if not breadcrumb:
        return "Unknown"
    links = breadcrumb.find_all('a')
    return links[-1].get_text(strip=True) if links else "Unknown"


def extract_url(session: requests.Session, page_number: int) -> list[str]:
    url_list = []
    for page in range(1,page_number + 1):
        url = f"https://books.toscrape.com/catalogue/page-{page}.html"
        try:
            response = session.get(url, timeout = 10)
            response.encoding = 'utf-8'
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Error on page {page} : {e}")
            continue

        soup = BeautifulSoup(response.text, 'html.parser')
        for h3 in soup.find_all('h3')[:20]:
            a_tag = h3.find('a')
            if a_tag and a_tag.get('href'):
                url_list.append(urljoin(url, a_tag['href']))
        time.sleep(0.5)
    return url_list

def extract_book_details(session: requests.Session, urls: list[str]) -> pd.DataFrame:
    book_details = []

    for idx, book_url in enumerate(urls, start = 1):
        try:
            response = session.get(book_url, timeout = 10)
            response.encoding = 'utf-8'
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"[WARN] Error accessing book {book_url}: {e}")
            continue

        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table', class_='table table-striped')
        title_tag = soup.find('h1')

        print(f"[{idx}/{len(urls)}] Scraping book...")

        book_details.append({
            'Title': title_tag.get_text(strip=True) if title_tag else "N/A",
            'Genre': extract_genre(soup),
            'Rating': extract_rating(soup),
            'Price': parse_float_from_text(get_table_cell_text(table, "Price (excl. tax)")),
            'Tax': parse_float_from_text(get_table_cell_text(table, "Tax")),
            'Availability': parse_int_from_text(get_table_cell_text(table, "Availability"))
        })
        
        time.sleep(0.5)
    return pd.DataFrame(book_details)
    
def clean_data_frame(df_raw: pd.DataFrame) -> pd.DataFrame:
    if df_raw.empty:
        return df_raw
    df_raw['Total_Price'] = (df_raw['Price'] + df_raw['Tax']).round(2)
    df_raw['Storage_Value'] = (df_raw['Total_Price'] * df_raw['Availability']).round(2)
    return df_raw
    

def group_data_frame(df_clean: pd.DataFrame) -> pd.DataFrame:
    if df_clean.empty:
        return df_clean
    return df_clean.groupby('Genre').agg(
        Book_Count=('Title', 'count'),
        Avg_Total_Price=('Total_Price', 'mean'),
        Total_Storage_Value=('Storage_Value', 'sum'),
    ).round(2).reset_index()

def export_data_frame(clean: pd.DataFrame, summary: pd.DataFrame) -> None:
    if clean.empty:
        print("[WARN] No data to export.")
        return
    clean = clean.sort_values(by = 'Storage_Value', ascending = False)
    with pd.ExcelWriter('Full_Catalogue.xlsx', engine = 'openpyxl') as writer:
        clean.to_excel(writer, sheet_name = "Full_Catalogue", index = False)
        summary.to_excel(writer, sheet_name = "Category_Summary", index = False)

if __name__ == "__main__":
    page_num = 2
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    with requests.Session() as session:
        session.headers.update(headers)
        url_list = extract_url(session, page_num)
        df_raw = extract_book_details(session, url_list)

    clean_df = clean_data_frame(df_raw)
    summary_df = group_data_frame(clean_df)
    export_data_frame(clean_df, summary_df)
    print("Done! Exported Full_Catalogue.xlsx")
    