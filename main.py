import requests
from bs4 import BeautifulSoup
import pandas as pd
from config import SCRAPE_CONFIG

headers = [
    'Cod post',
    'Localitate [Mediu]',
    'Unitate de învăţământ [Unitate de învăţământ cu statut juridic de care aparţine] [Alte unităţi]',
    'Nivel de învăţământ',
    'Disciplină [Alte discipline]',
    'Număr ore trunchi comun / opţionale',
    'Detalii',
    'Viabilitate Statut',
    'Post: 1. complet 2. pentru nevăzători 3. restrangere prin transfer consimtit 4. condiţii specifice pentru pretransfer 5. contine ore solicitate la intregirea normei did. ',
    '1. Proba intensiv-bilingv 2. Proba orală 1 3. Proba orală 2 ',
]

def scrape_url(base_url, keyword):
    """Scrape data from a URL for a specific keyword"""
    data = []
    page = 1
    
    while True:
        url = base_url.format(page)
        try:
            response = requests.get(url)
            if response.status_code != 200:
                break
            
            soup = BeautifulSoup(response.content, 'html.parser')
            table = soup.find('table')
            if not table:
                break
            
            rows = table.find_all('tr')
            for row in rows[1:]:  # skip header
                cells = row.find_all('td')
                if len(cells) > 4 and keyword in cells[4].get_text().upper():
                    row_data = []
                    for i, cell in enumerate(cells[:10]):
                        cell_text = cell.get_text()
                        if i == 7:  # Viabilitate Statut column - keep spacing, normalize newlines
                            # Replace multiple newlines with proper spacing
                            cell_text = '\n'.join(line.strip() for line in cell_text.split('\n') if line.strip())
                            row_data.append(cell_text)
                        elif i == 8 or i == 9:  # Proba and Post columns - keep spacing
                            # Normalize spacing for multiline columns
                            cell_text = '\n'.join(line.strip() for line in cell_text.split('\n') if line.strip())
                            row_data.append(cell_text)
                        else:
                            row_data.append(cell_text.strip())
                    data.append(row_data)
            
            page += 1
            if page > 100:  # safety limit
                break
        except Exception as e:
            print(f"Error processing page {page}: {e}")
            break
    
    return data

# Create Excel file with multiple sheets
with pd.ExcelWriter('titularizare_data.xlsx', engine='openpyxl') as writer:
    for url_config in SCRAPE_CONFIG:
        print(f"Scraping {url_config['sheet_name']}...")
        data = scrape_url(url_config['base_url'], url_config['keyword'])
        
        if data:
            df = pd.DataFrame(data, columns=headers)
            df.to_excel(writer, sheet_name=url_config['sheet_name'], index=False)
            print(f"✓ {url_config['sheet_name']}: {len(data)} rows saved")
        else:
            print(f"✗ {url_config['sheet_name']}: No data found")

print("\nScraping completed. Data saved to titularizare_data.xlsx")
