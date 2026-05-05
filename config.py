# Configuration file for titularizare scraper
# Automatically reads state codes from state_codes.csv and generates configurations for all pages

import csv

# Page type mappings
PAGE_TYPES = {
    "pct_lud": "complet nedeterminat",
    "pct_in_lud": "incomplet nedeterminat",
    "pcnt_lud": "complet determinat",
}

def generate_scrape_config():
    """Generate SCRAPE_CONFIG by reading state codes from CSV"""
    config = []
    
    try:
        with open('state_codes.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            states = list(reader)
    except FileNotFoundError:
        print("Warning: state_codes.csv not found")
        return config
    
    # Generate configuration for each state and page type
    for state in states:
        state_code = state['cod'].strip()
        state_name = state['județ'].strip()
        
        for page_type_key, page_type_name in PAGE_TYPES.items():
            config.append({
                "state_code": state_code,
                "state_name": state_name,
                "page_type": page_type_key,
                "page_type_name": page_type_name,
            })
    
    return config

SCRAPE_CONFIG = generate_scrape_config()
