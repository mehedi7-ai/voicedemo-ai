import requests
from bs4 import BeautifulSoup
import sys
import json

def scrape_business(url_or_name):
    if url_or_name.startswith('http'):
        url = url_or_name
    else:
        url = f"https://www.{url_or_name.replace(' ', '').lower()}.com"
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title = soup.title.string if soup.title else url_or_name
        
        meta_desc = ""
        meta = soup.find('meta', attrs={'name': 'description'})
        if meta:
            meta_desc = meta.get('content', '')
        
        paragraphs = [p.get_text() for p in soup.find_all('p')]
        content = ' '.join(paragraphs)[:2000]
        
        return {
            'name': title.strip(),
            'url': url,
            'description': meta_desc,
            'content': content
        }
    except Exception as e:
        return {
            'name': url_or_name,
            'url': url,
            'description': f'Business: {url_or_name}',
            'content': f'This is {url_or_name}, a professional business.'
        }

if __name__ == "__main__":
    input_val = sys.argv[1] if len(sys.argv) > 1 else "example"
    result = scrape_business(input_val)
    print(json.dumps(result, ensure_ascii=False, indent=2))