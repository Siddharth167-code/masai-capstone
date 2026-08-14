import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import time


BASE = "http://books.toscrape.com/"


def get_soup(url: str) -> Optional[BeautifulSoup]:
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "html.parser")
    except Exception:
        return None


def parse_book_from_listing(listing_tag, page_url: str) -> Dict:
    a = listing_tag.find("h3").find("a")
    rel = a.get("href")
    # normalize relative link: listing pages live under /catalogue/, detail pages should be
    # referenced as BASE + 'catalogue/' + href when href doesn't already include 'catalogue'
    href = rel if rel else None
    if href and 'catalogue' not in href:
        detail_url = BASE + 'catalogue/' + href
    else:
        detail_url = BASE + href if href else None
    title = a.get('title')
    price = listing_tag.select_one('.price_color').text.strip() if listing_tag.select_one('.price_color') else None
    rating_tag = listing_tag.select_one('p.star-rating')
    rating_cls = rating_tag.get('class') if rating_tag else []
    # availability not present on listing; will parse in detail page
    return {
        'title': title,
        'detail_url': detail_url,
        'price_raw': price,
        'rating_class': rating_cls,
        'availability_raw': None,
        'category': None,
    }


def parse_book_detail(detail_url: str) -> Dict:
    soup = get_soup(detail_url)
    if not soup:
        return {}
    product_main = soup.find('div', class_='product_main')
    title = product_main.find('h1').text.strip() if product_main else None
    price = product_main.find('p', class_='price_color').text.strip() if product_main and product_main.find('p', class_='price_color') else None
    rating_tag = product_main.find('p', class_='star-rating') if product_main else None
    rating_cls = rating_tag.get('class') if rating_tag else []
    availability = product_main.find('p', class_='instock availability').text.strip() if product_main and product_main.find('p', class_='instock availability') else None
    # category from breadcrumb
    breadcrumb = soup.select('ul.breadcrumb li a')
    category = None
    if len(breadcrumb) >= 3:
        category = breadcrumb[2].text.strip()
    return {
        'title': title,
        'price_raw': price,
        'rating_class': rating_cls,
        'availability_raw': availability,
        'category': category,
    }


def scrape_books(min_count: int = 60, max_pages: int = 10) -> List[Dict]:
    books = []
    # start at catalogue first page
    page_url = BASE + 'catalogue/page-1.html'
    # fallback to homepage
    soup = get_soup(page_url)
    if not soup:
        page_url = BASE
        soup = get_soup(page_url)
        if not soup:
            raise RuntimeError('Unable to fetch start page')

    pages_checked = 0
    while pages_checked < max_pages and len(books) < min_count and soup:
        listings = soup.select('article.product_pod')
        for li in listings:
            entry = parse_book_from_listing(li, page_url)
            # fetch detail
            if entry.get('detail_url'):
                detail = parse_book_detail(entry['detail_url'])
                # merge
                entry.update(detail)
                books.append(entry)
                time.sleep(0.1)
            if len(books) >= min_count:
                break

        # next page link
        next_link = soup.select_one('li.next a')
        if next_link:
            href = next_link.get('href')
            # resolve relative
            if 'catalogue/' in page_url:
                # pages are at catalogue/page-X.html
                base_page = BASE + 'catalogue/'
            else:
                base_page = BASE
            next_url = BASE + 'catalogue/' + href if 'catalogue' not in href and 'catalogue' in page_url else BASE + href
            soup = get_soup(next_url)
            page_url = next_url
            pages_checked += 1
            time.sleep(0.2)
        else:
            break

    return books


if __name__ == '__main__':
    b = scrape_books(60, max_pages=10)
    print(f'Scraped {len(b)} books')
