import requests
from bs4 import BeautifulSoup
import pandas as pd
from config import SCRAPE_CONFIG

headers = [
    'Județ',
    'Tip pozitie',
    'Cod post',
    'Localitate [Mediu]',
    'Unitate de învăţământ [Unitate de învăţământ cu statut juridic de care aparţine] [Alte unităţi]',
    'Nivel de învăţământ',
    'Disciplină [Alte discipline]',
    'Număr ore trunchi comun / opţionale',
    'Detalii',
    'Viabilitate Statut',
    'Post: 1. complet 2. pentru nevăzători 3. restrangere prin transfer consimtit 4. condiţii specifice pentru pretransfer 5. contine ore solicitate la intregirea normei did. ',
    '1. Probă practică / Inspecţie specială 2. Specialitate',
    '1. Proba intensiv-bilingv 2. Proba orală 1 3. Proba orală 2 ',
    'Avize şi atestate: 1. de culte 2. de alternativ',
]

def scrape_url(state_code, page_type, discipline_filter="LIMBA ENGLEZA"):
    """Scrape data from a URL for a specific state and page type, filtered by discipline"""
    data = []
    page = 1
    
    while True:
        # Construct URL with state code and page type
        url = f"https://titularizare.edu.ro/2026/generated/files/j/{state_code}/{page_type}/page_{page}.html"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                break
            
            soup = BeautifulSoup(response.content, 'html.parser')
            tables = soup.find_all('table')
            if not tables or len(tables) < 5:
                break
            
            # The data table is typically the 5th table (index 4)
            table = tables[4]
            rows = table.find_all('tr')
            if len(rows) <= 1:  # only header row
                break
            
            for row in rows[1:]:  # skip header
                cells = row.find_all('td')
                if len(cells) >= 12:
                    # Check if row matches discipline filter (column 4)
                    discipline_text = cells[4].get_text().upper()
                    if discipline_filter not in discipline_text:
                        continue
                    
                    row_data = []
                    for i, cell in enumerate(cells[:12]):
                        cell_text = cell.get_text()
                        # Normalize spacing for multiline columns (7-11)
                        if i >= 7:
                            cell_text = '\n'.join(line.strip() for line in cell_text.split('\n') if line.strip())
                        else:
                            cell_text = cell_text.strip()
                        row_data.append(cell_text)
                    data.append(row_data)
            
            page += 1
            if page > 100:  # safety limit
                break
        except Exception as e:
            print(f"Error processing {state_code}/{page_type} page {page}: {e}")
            break
    
    return data

# Create single Excel file with all data
all_data = []
total_rows = 0

for config in SCRAPE_CONFIG:
    state_code = config['state_code']
    state_name = config['state_name']
    page_type = config['page_type']
    page_type_name = config['page_type_name']
    
    print(f"Scraping {state_name} - {page_type_name}...")
    data = scrape_url(state_code, page_type, discipline_filter="LIMBA ENGLEZA")
    
    if data:
        # Add state and page type columns to each row
        for row in data:
            all_data.append([state_name, page_type_name] + row)
        print(f"✓ {state_name} - {page_type_name}: {len(data)} rows")
        total_rows += len(data)
    else:
        print(f"✗ {state_name} - {page_type_name}: No data found")

# Export all data to single sheet
if all_data:
    df = pd.DataFrame(all_data, columns=headers)
    df.to_excel('titularizare_data.xlsx', sheet_name='Titularizare', index=False)
    print(f"\nScraping completed. Total rows: {total_rows}")
    print(f"Data saved to titularizare_data.xlsx (single sheet 'Titularizare')")
    print(f"You can filter by 'Județ' and 'Tip pozitie' columns in Excel")
else:
    print("No data found")
