import requests
from bs4 import BeautifulSoup
import sys
import json


def _name_from_input(url_or_name):
    """Extract a readable business name from a URL or plain string."""
    name = url_or_name
    for prefix in ('https://', 'http://', 'www.'):
        name = name.replace(prefix, '')
    name = name.split('/')[0]          # drop paths
    name = name.split('.')[0]          # drop TLD
    return name.capitalize()


def _fallback_info(url_or_name, url):
    """Return a minimal business_info when scraping is impossible."""
    name = _name_from_input(url_or_name)
    return {
        'name': name,
        'url': url,
        'description': f'{name} is a professional business dedicated to excellence.',
        'content': (
            f'Welcome to {name}. We provide top-quality products and services '
            f'to our valued customers. Our team is passionate about delivering '
            f'outstanding results and exceptional experiences.'
        ),
        'scraped': False,
    }


def scrape_business(url_or_name, timeout=15):
    if url_or_name.startswith('http'):
        url = url_or_name
    else:
        url = f"https://www.{url_or_name.replace(' ', '').lower()}.com"

    try:
        headers = {
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/124.0 Safari/537.36'
            )
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        title = (soup.title.string or '').strip() or _name_from_input(url_or_name)

        meta_desc = ''
        meta = soup.find('meta', attrs={'name': 'description'})
        if meta:
            meta_desc = meta.get('content', '').strip()

        paragraphs = [p.get_text(separator=' ', strip=True) for p in soup.find_all('p')]
        content = ' '.join(paragraphs)[:2000]

        # If the page gave almost nothing useful, supplement with fallback content
        if not meta_desc and not content:
            fallback = _fallback_info(url_or_name, url)
            return {**fallback, 'name': title, 'scraped': True}

        return {
            'name': title,
            'url': url,
            'description': meta_desc,
            'content': content,
            'scraped': True,
        }

    except requests.exceptions.Timeout:
        print(f"[scraper] Timeout reaching {url} — using fallback.")
        return _fallback_info(url_or_name, url)

    except requests.exceptions.ConnectionError:
        print(f"[scraper] Cannot connect to {url} — using fallback.")
        return _fallback_info(url_or_name, url)

    except requests.exceptions.HTTPError as e:
        print(f"[scraper] HTTP {e.response.status_code} from {url} — using fallback.")
        return _fallback_info(url_or_name, url)

    except Exception as e:
        print(f"[scraper] Unexpected error ({e}) — using fallback.")
        return _fallback_info(url_or_name, url)


if __name__ == "__main__":
    input_val = sys.argv[1] if len(sys.argv) > 1 else "example"
    result = scrape_business(input_val)
    print(json.dumps(result, ensure_ascii=False, indent=2))
