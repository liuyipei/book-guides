#!/usr/bin/env python3
"""
Pass 1: Scrape all episodes and save raw data
Use this when you want to re-scrape without re-processing
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from pathlib import Path
from urllib.parse import urljoin
import sys

BASE_URL = "https://www.ezrakleinbooks.com"
OUTPUT_DIR = Path("raw_data")
OUTPUT_DIR.mkdir(exist_ok=True)

EPISODES_FILE = OUTPUT_DIR / "episodes_list.json"
FAILED_FILE = OUTPUT_DIR / "failed_urls.json"

def get_page(url):
    """Fetch a page with rate limiting"""
    time.sleep(0.5)  # Shorter delay for speed
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return None

def get_episode_links():
    """Get all episode URLs"""
    print("Getting episode list...")
    html = get_page(f"{BASE_URL}/episodes/")
    if not html:
        return []
    
    soup = BeautifulSoup(html, 'html.parser')
    seen_urls = set()
    episodes = []
    
    # Find all /episode/ links
    for link in soup.find_all('a', href=lambda x: x and x.startswith('/episode/')):
        href = link['href']
        text = link.get_text(strip=True)
        
        # Skip if not a real episode title
        if not text or len(text) < 10 or text in ['View', 'Most Recent Episode']:
            continue
        
        url = urljoin(BASE_URL, href)
        if url not in seen_urls:
            seen_urls.add(url)
            episodes.append({'url': url, 'title': text})
    
    return episodes

def scrape_episode(url):
    """Scrape single episode"""
    html = get_page(url)
    if not html:
        return None
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Extract title from meta tag
    title_tag = soup.find('title')
    title = title_tag.get_text(strip=True).replace('| Ezra Klein Books', '').strip() if title_tag else None
    
    # Extract description
    description = ""
    for div in soup.find_all('div', class_=lambda x: x and 'line-clamp' in x if x else False):
        text = div.get_text(strip=True)
        if len(text) > 30:
            description = text
            break
    
    # Save raw HTML for manual inspection if needed
    filename = url.rstrip('/').split('/')[-1]
    html_file = OUTPUT_DIR / f"{filename}.html"
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    # Extract book links
    books = []
    for link in soup.find_all('a', href=lambda x: x and '/book/' in x if x else False):
        book_url = urljoin(BASE_URL, link['href'])
        book_title = link.get_text(strip=True)
        if book_title:
            books.append({'title': book_title, 'url': book_url})
    
    return {
        'title': title,
        'url': url,
        'description': description,
        'books': books,
        'html_file': str(html_file)
    }

def main():
    print("=" * 60)
    print("Pass 1: Scrape Episodes")
    print("=" * 60)
    
    # Get episode list
    episodes = get_episode_links()
    print(f"Found {len(episodes)} episodes")
    
    if not episodes:
        print("No episodes found. Exiting.")
        return
    
    # Scrape each episode
    results = []
    failed = []
    
    print("\nScraping episodes...")
    for i, episode in enumerate(episodes, 1):
        print(f"  [{i}/{len(episodes)}] {episode['title'][:50]}...", end='\r', flush=True)
        result = scrape_episode(episode['url'])
        if result:
            results.append(result)
        else:
            failed.append(episode['url'])
    
    # Save results
    with open(EPISODES_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    with open(FAILED_FILE, 'w', encoding='utf-8') as f:
        json.dump(failed, f, indent=2)
    
    print("\n" + "=" * 60)
    print(f"Scraping complete!")
    print(f"  Success: {len(results)} episodes")
    print(f"  Failed: {len(failed)} episodes")
    print(f"  Data saved to: {EPISODES_FILE}")
    print(f"  Failed URLs saved to: {FAILED_FILE}")
    print(f"  Raw HTML saved to: {OUTPUT_DIR}/")
    print("=" * 60)

if __name__ == "__main__":
    main()