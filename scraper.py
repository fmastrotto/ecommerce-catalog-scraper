import pandas as pd
from bs4 import BeautifulSoup
import requests
import time
from urllib.parse import urljoin

def extractUrl(headers, page_number):
    url_list = []
    for page in range(1,page_number + 1):
        url = f"https://books.toscrape.com/catalogue/page-{page}.html"
        try:
            response = requests.get(url,headers = headers, timeout = 10)
            response.encoding = 'utf-8'
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Error on page {page} : {e}")
            continue
        soup = BeautifulSoup(response.text, 'html.parser')
        for h3 in soup.find_all('h3')[:20]:
            relative_link = h3.find('a')['href']
            complete_url = urljoin(url, relative_link)
            url_list.append(complete_url)
    return url_list

def extractBookDetails(urls, headers):
    book_details = []
    star_rating = {'One':1, 'Two':2, 'Three':3, 'Four':4, 'Five':5}
    for book in urls:
        try:
            response = requests.get(book,headers = headers, timeout = 10)
            response.encoding = 'utf-8'
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Error while accessing book {book}")
            continue
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table', class_ ='table table-striped')
        links = soup.find('ul', class_ ='breadcrumb').find_all('a')
        print("Scraping books...")
        book_details.append({
            'Title' : soup.find('h1').text.strip(),
            'Genre' : links[-1].text.strip(),
            'Rating': star_rating[soup.find('p', class_ = 'star-rating')['class'][1]],
            'Price' : table.find('th',string = "Price (excl. tax)").find_next_sibling('td').text.strip().replace('£',''),
            'Tax' : table.find('th', string = "Tax").find_next_sibling('td').text.strip().replace('£',''),
            'Availability' : table.find('th', string = "Availability").find_next_sibling('td').text.split()[2].replace('(','').replace(')','').strip()
        })
        time.sleep(1)
    df = pd.DataFrame(book_details)
    return df
    
def cleanDataFrame(df_raw):
    df_raw['Price'] = df_raw['Price'].astype(float)
    df_raw['Tax'] = df_raw['Tax'].astype(float)
    raw_price = df_raw['Price']
    taxes = df_raw['Tax']
    df_raw['Total_Price'] = raw_price + taxes
    total_price = df_raw['Total_Price']
    availability = df_raw['Availability'].astype(float)
    df_raw['Storage_Value'] = total_price * availability
    return df_raw
    

def groupDataFrame(df_raw):
    category_df = df_raw.groupby('Genre').agg({
            'Title' : 'count',
            'Total_Price' : 'mean',
            'Storage_Value' : 'sum'
    }).reset_index()
    return category_df

def exportDataFrame(clean, filter):
    clean = clean.sort_values(by = 'Storage_Value', ascending = False)
    with pd.ExcelWriter('Full_Catalogue.xlsx', engine = 'openpyxl') as writer:
        clean.to_excel(writer, sheet_name = "First_Page", index = False)
        filter.to_excel(writer, sheet_name = "Second_Page", index = False)

if __name__ == "__main__":
    page_num = 2
    headers = {"User-Agent" : "Mozilla/5.0"}
    url_list = extractUrl(headers, page_num)
    df_raw = extractBookDetails(url_list, headers)
    clean_df = cleanDataFrame(df_raw)
    filtered_df = groupDataFrame(clean_df)
    exportDataFrame(clean_df, filtered_df)
    