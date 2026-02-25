#!/usr/bin/env python3
"""
Scraper for ezrakleinbooks.com - Extracts book recommendations from The Ezra Klein Show
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import os
import re
from urllib.parse import urljoin
from pathlib import Path

BASE_URL = "https://www.ezrakleinbooks.com"
OUTPUT_DIR = Path("/Users/yiliu/repos/book-guides/ezra-klein-show")

# Create output directories
(OUTPUT_DIR / "episodes").mkdir(parents=True, exist_ok=True)
(OUTPUT_DIR / "books").mkdir(parents=True, exist_ok=True)
(OUTPUT_DIR / "analysis").mkdir(parents=True, exist_ok=True)

def get_page(url):
    """Fetch a page with rate limiting"""
    time.sleep(1)  # Be respectful
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def extract_episode_links():
    """Get all episode links from the episodes page"""
    print("Fetching episode list...")
    html = get_page(f"{BASE_URL}/episodes/")
    if not html:
        return []
    
    soup = BeautifulSoup(html, 'html.parser')
    seen_urls = set()
    
    # Find all links to /episode/ pages
    all_episode_links = soup.find_all('a', href=lambda x: x and x.startswith('/episode/'))
    
    print(f"Found {len(all_episode_links)} total /episode/ links on page")
    
    # Collect all candidate links first
    candidates = []
    for a in all_episode_links:
        href = a['href']
        full_url = urljoin(BASE_URL, href)
        title = a.get_text(strip=True)
        
        # Filter out navigation links and empty titles
        skip_titles = ['View', 'Most Recent Episode', 'Load More']
        skip_patterns = ['books', 'recommended']
        
        if title and len(title) > 10 and title not in skip_titles:
            # Skip if it contains book-related text
            if not any(pattern in title.lower() for pattern in skip_patterns):
                candidates.append({
                    'url': full_url,
                    'title': title
                })
    
    # Now deduplicate by URL, keeping the first (best) match
    episode_links = []
    seen_urls = set()
    for candidate in candidates:
        if candidate['url'] not in seen_urls:
            seen_urls.add(candidate['url'])
            episode_links.append(candidate)
    
    print(f"Filtered to {len(episode_links)} unique episodes")
    return episode_links

def scrape_episode(url):
    """Scrape a single episode page"""
    html = get_page(url)
    if not html:
        return None
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Extract episode title - look for h1 or h2
    title = None
    for h in soup.find_all(['h1', 'h2']):
        text = h.get_text(strip=True)
        if text and len(text) > 10 and 'book' not in text.lower():
            title = text
            break
    
    if not title:
        return None
    
    # Extract description from the episode card content
    description = ""
    # Look for the main description div (usually has line-clamp classes)
    desc_candidates = soup.find_all('div', class_=re.compile(r'line-clamp'))
    for desc in desc_candidates:
        text = desc.get_text(strip=True)
        if text and len(text) > 50:  # Real descriptions are longer
            description = text
            break
    
    # Extract recommended books
    books = []
    # Look for the "Books recommended:" section
    book_sections = soup.find_all(string=lambda text: text and 'Books recommended:' in text)
    
    for section in book_sections:
        # Find the parent div and then the next sibling ul
        parent = section.parent
        if parent:
            ul = parent.find_next('ul')
            if ul:
                for li in ul.find_all('li'):
                    # Find book link
                    book_link = li.find('a', href=lambda x: x and '/book/' in x)
                    if book_link:
                        book_title = book_link.get_text(strip=True)
                        # Remove emoji prefix if present
                        book_title = re.sub(r'^[^\w]+\s*', '', book_title)
                        book_url = urljoin(BASE_URL, book_link['href'])
                        
                        # Try to find author
                        author = ""
                        author_span = li.find('span', class_='inter')
                        if author_span:
                            author = author_span.get_text(strip=True)
                        
                        books.append({
                            'title': book_title,
                            'author': author,
                            'url': book_url
                        })
    
    return {
        'title': title,
        'url': url,
        'description': description,
        'books': books
    }

def scrape_book(url):
    """Scrape a single book page"""
    html = get_page(url)
    if not html:
        return None
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Extract book title
    title = soup.find('h1')
    book_title = title.get_text(strip=True) if title else None
    if not book_title or book_title == "None":
        return None
    
    # Extract author
    author = ""
    author_div = soup.find('div', string=lambda text: text and 'Author:' in text)
    if author_div:
        author_span = author_div.find_next('span', class_='font-semibold')
        if author_span:
            author = author_span.get_text(strip=True)
    
    # Extract description
    description = ""
    desc_div = soup.find('div', class_='line-clamp-2')
    if desc_div:
        description = desc_div.get_text(strip=True)
    
    # Extract recommendation count
    times_recommended = 0
    count_div = soup.find('div', string=lambda text: text and 'Times Recommended:' in text)
    if count_div:
        count_span = count_div.find_next('span', class_='font-semibold')
        if count_span:
            try:
                times_recommended = int(count_span.get_text(strip=True))
            except:
                pass
    
    # Extract episodes
    episodes = []
    episode_links = soup.find_all('a', href=lambda x: x and '/episode/' in x)
    seen_episodes = set()
    for link in episode_links:
        episode_title = link.get_text(strip=True)
        episode_url = urljoin(BASE_URL, link['href'])
        if episode_title and episode_title not in ['Most Recent Episode', 'View'] and episode_url not in seen_episodes:
            episodes.append({
                'title': episode_title,
                'url': episode_url
            })
            seen_episodes.add(episode_url)
    
    return {
        'title': book_title,
        'url': url,
        'author': author,
        'description': description,
        'times_recommended': times_recommended,
        'episodes': episodes
    }

def sanitize_filename(name):
    """Create a safe filename from a title"""
    # Remove or replace problematic characters
    name = re.sub(r'[^\w\s-]', '', name)
    name = name.strip().replace(' ', '-')
    name = re.sub(r'-+', '-', name)  # Replace multiple hyphens
    return name[:100]  # Limit length

def save_episode_markdown(episode):
    """Save episode as markdown file"""
    safe_title = sanitize_filename(episode['title'])
    if not safe_title:
        return False
    
    filename = OUTPUT_DIR / "episodes" / f"{safe_title}.md"
    
    content = f"# {episode['title']}\n\n"
    content += f"**Source:** {episode['url']}\n\n"
    content += f"## Description\n\n{episode['description']}\n\n"
    
    if episode['books']:
        content += f"## Recommended Books ({len(episode['books'])})\n\n"
        for i, book in enumerate(episode['books'], 1):
            content += f"{i}. **{book['title']}** by {book['author']}\n"
            content += f"   - [Book Page]({book['url']})\n\n"
    else:
        content += "## Recommended Books\n\nNo books were recommended in this episode.\n"
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ Saved: {safe_title}.md")
        return True
    except Exception as e:
        print(f"✗ Error saving {filename}: {e}")
        return False

def save_book_markdown(book):
    """Save book as markdown file"""
    safe_title = sanitize_filename(book['title'])
    if not safe_title:
        return False
    
    filename = OUTPUT_DIR / "books" / f"{safe_title}.md"
    
    content = f"# {book['title']}\n\n"
    content += f"**Author:** {book['author']}\n\n"
    content += f"**Source:** {book['url']}\n\n"
    content += f"**Times Recommended:** {book['times_recommended']}\n\n"
    content += f"## Description\n\n{book['description']}\n\n"
    
    if book['episodes']:
        content += f"## Recommended in {len(book['episodes'])} Episode(s)\n\n"
        for i, episode in enumerate(book['episodes'], 1):
            content += f"{i}. [{episode['title']}]({episode['url']})\n\n"
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ Saved: {safe_title}.md")
        return True
    except Exception as e:
        print(f"✗ Error saving {filename}: {e}")
        return False

def main():
    print("=" * 60)
    print("Ezra Klein Show Book Recommendations Scraper")
    print("=" * 60)
    print(f"Output directory: {OUTPUT_DIR}\n")
    
    # Scrape episodes
    episode_links = extract_episode_links()
    
    if not episode_links:
        print("No episodes found. Exiting.")
        return
    
    all_books = {}  # Use a dict to deduplicate books by URL
    saved_episodes = []
    
    for i, episode_info in enumerate(episode_links, 1):
        print(f"\n[{i}/{len(episode_links)}] Scraping: {episode_info['title']}")
        episode = scrape_episode(episode_info['url'])
        
        if episode:
            if save_episode_markdown(episode):
                saved_episodes.append(episode['title'])
                # Collect book URLs
                for book in episode['books']:
                    if book['url'] not in all_books:
                        all_books[book['url']] = book
        else:
            print(f"  ✗ Failed to scrape episode")
    
    print(f"\n{'=' * 60}")
    print(f"Summary:")
    print(f"  - Episodes found: {len(episode_links)}")
    print(f"  - Episodes saved: {len(saved_episodes)}")
    print(f"  - Unique books found: {len(all_books)}")
    print(f"{'=' * 60}\n")
    
    # Now scrape each book
    for i, (url, book_info) in enumerate(all_books.items(), 1):
        print(f"\n[{i}/{len(all_books)}] Scraping book: {book_info['title']}")
        book = scrape_book(url)
        if book:
            save_book_markdown(book)
        else:
            print(f"  ✗ Failed to scrape book")
    
    # Save raw data
    raw_data = {
        'scraped_date': time.strftime('%Y-%m-%d %H:%M:%S'),
        'episodes_scraped': len(episode_links),
        'episodes_saved': len(saved_episodes),
        'books_scraped': len(all_books)
    }
    
    stats_file = OUTPUT_DIR / 'stats.json'
    with open(stats_file, 'w', encoding='utf-8') as f:
        json.dump(raw_data, f, indent=2)
    
    print(f"\n{'=' * 60}")
    print("Scraping complete!")
    print(f"Data saved to: {OUTPUT_DIR}")
    print(f"Statistics saved to: {stats_file}")
    print(f"{'=' * 60}")

if __name__ == "__main__":
    main()