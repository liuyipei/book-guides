#!/usr/bin/env python3
"""Manual scraping of failed episodes"""

import requests
from bs4 import BeautifulSoup
import json
import time
from urllib.parse import urljoin

BASE_URL = "https://www.ezrakleinbooks.com"

def scrape_episode_manual(url, title_override=None):
    """Scrape episode with flexible title extraction"""
    print(f"Scraping: {url}")
    time.sleep(1)
    
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        html = response.text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Try multiple strategies for title extraction
    title = None
    
    # Strategy 1: Page title meta tag
    title_tag = soup.find('title')
    if title_tag:
        title = title_tag.get_text(strip=True).replace('| Ezra Klein Books', '').strip()
        print(f"  Found title from meta: {title[:50]}...")
    
    # Strategy 2: Look for h1
    if not title:
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)
            print(f"  Found title from h1: {title[:50]}...")
    
    # Strategy 3: Use override if provided
    if title_override:
        title = title_override
        print(f"  Using override title: {title[:50]}...")
    
    if not title or len(title) < 5:
        print(f"  ERROR: Could not find valid title")
        return None
    
    # Extract metadata
    metadata = {}
    
    # Look for date
    date_tag = soup.find('time') or soup.find('span', class_=lambda x: x and 'date' in x.lower())
    if date_tag:
        metadata['date'] = date_tag.get('datetime', '') or date_tag.get_text(strip=True)
        print(f"  Found date: {metadata['date']}")
    
    # Look for duration
    duration = soup.find(string=lambda x: x and 'minutes' in x.lower() if x else False)
    if duration:
        metadata['duration'] = duration.strip()
    
    # Extract description
    description = ""
    desc_candidates = soup.find_all('div', class_=lambda x: x and 'line-clamp' in x if x else False)
    for desc in desc_candidates:
        text = desc.get_text(strip=True)
        if text and len(text) > 30:
            description = text
            break
    
    # Extract books - look for /book/ links
    books = []
    book_links = soup.find_all('a', href=lambda x: x and '/book/' in x if x else False)
    seen_books = set()
    
    for link in book_links:
        book_url = urljoin(BASE_URL, link['href'])
        book_title = link.get_text(strip=True)
        
        if book_title and book_url not in seen_books:
            seen_books.add(book_url)
            
            # Try to find author
            author = ""
            parent = link.parent
            if parent:
                author_span = parent.find('span', class_=lambda x: x and 'inter' in x.lower() if x else False)
                if author_span:
                    author = author_span.get_text(strip=True)
            
            books.append({
                'title': book_title,
                'author': author,
                'url': book_url
            })
    
    print(f"  Found {len(books)} books")
    
    return {
        'title': title,
        'url': url,
        'description': description,
        'books': books,
        'metadata': metadata
    }

# Failed episodes
failed_episodes = [
    "https://www.ezrakleinbooks.com/episode/the-opinions-bernie-sanders-and-ruben-gallego/",
    "https://www.ezrakleinbooks.com/episode/what-i-learned-in-2025/",
    "https://www.ezrakleinbooks.com/episode/interesting-times-she-exposed-epstein-and-shares-magas-anger/",
    "https://www.ezrakleinbooks.com/episode/fareed-zakaria-thinks-steve-bannon-got-one-thing-right/",
    "https://www.ezrakleinbooks.com/episode/what-were-democrats-thinking/",
    "https://www.ezrakleinbooks.com/episode/the-blue-wave-cometh/",
    "https://www.ezrakleinbooks.com/episode/this-is-how-the-democratic-party-beats-trump/",
    "https://www.ezrakleinbooks.com/episode/a-breath-of-fresh-air-with-brian-eno/",
    "https://www.ezrakleinbooks.com/episode/if-democrats-have-a-better-plan-id-like-to-hear-it/",
    "https://www.ezrakleinbooks.com/episode/your-questions-and-criticisms-of-our-recent-shows/",
    "https://www.ezrakleinbooks.com/episode/why-american-jews-no-longer-understand-one-another/",
]

print("="*60)
print("Manual Scraping of Failed Episodes")
print("="*60)

results = []
for url in failed_episodes:
    episode = scrape_episode_manual(url)
    if episode:
        results.append(episode)
        print(f"  ✓ SUCCESS\n")
    else:
        print(f"  ✗ FAILED\n")
    print()

print("="*60)
print(f"Successfully scraped {len(results)}/{len(failed_episodes)} episodes")
print("="*60)

# Save results
with open('manual_scrape_results.json', 'w') as f:
    json.dump(results, f, indent=2)

print("Saved to manual_scrape_results.json")
