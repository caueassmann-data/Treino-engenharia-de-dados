import requests
from bs4 import BeautifulSoup

url = "https://www.immobiliare.it/affitto-case/milano/bilocale-trilocale/?criterio=rilevanza"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

print(f"Testing connection to: {url}")
try:
    res = requests.get(url, headers=headers, timeout=15)
    print(f"Status Code: {res.status_code}")
    
    if res.status_code == 200:
        soup = BeautifulSoup(res.text, 'html.parser')
        # Try to find any price on the page to validate if the structure changed
        prices = [p.get_text() for p in soup.select('.in-card__price')]
        print(f"Prices found on page: {len(prices)}")
        if prices:
            print(f"Price example: {prices[0]}")
        else:
            print("[WARNING] No prices found. The website structure might have changed.")
            # Print HTML snippet for analysis if necessary
            # print(res.text[:1000]) 
    else:
        print(f"[ERROR] Website returned error {res.status_code}. Likely a bot block.")
except Exception as e:
    print(f"Connection error: {e}")
