#!/usr/bin/env python3
"""
Pass 2: Process saved episode files and create masterlist
Runs fast - no HTTP requests needed
"""

import json
from pathlib import Path
from collections import Counter

INPUT_FILE = Path("raw_data/episodes_list.json")
OUTPUT_FILE = Path("BOOK_MASTERLIST.md")
JSON_OUTPUT = Path("book_masterlist.json")

def process_episodes():
    """Process saved episode data"""
    if not INPUT_FILE.exists():
        print(f"Error: {INPUT_FILE} not found!")
        print("Run pass1_scrape.py first.")
        return None, None
    
    print(f"Loading {INPUT_FILE}...")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        episodes = json.load(f)
    
    print(f"Loaded {len(episodes)} episodes")
    
    # Collect all books
    all_books = {}
    total_books = 0
    
    for episode in episodes:
        episode_title = episode.get('title', 'Unknown')
        episode_url = episode.get('url', '')
        
        for book in episode.get('books', []):
            book_key = book['url']
            
            if book_key not in all_books:
                all_books[book_key] = {
                    'title': book['title'],
                    'url': book['url'],
                    'episodes': []
                }
            
            all_books[book_key]['episodes'].append({
                'title': episode_title,
                'url': episode_url
            })
            total_books += 1
    
    print(f"Found {len(all_books)} unique books ({total_books} total mentions)")
    
    return all_books, episodes

def create_masterlist(books, episodes):
    """Create masterlist markdown"""
    print(f"\nCreating {OUTPUT_FILE}...")
    
    # Sort books by recommendation count
    sorted_books = sorted(
        books.values(),
        key=lambda x: len(x['episodes']),
        reverse=True
    )
    
    content = "# Ezra Klein Show - Book Masterlist\n\n"
    content += f"**Total Books:** {len(books)}\n\n"
    content += f"**Total Episodes:** {len(episodes)}\n\n"
    content += "---\n\n"
    
    for i, book in enumerate(sorted_books, 1):
        content += f"## {i}. {book['title']}\n\n"
        content += f"**Recommended in {len(book['episodes'])} episode(s)**\n\n"
        content += f"**Book Page:** {book['url']}\n\n"
        content += "### Episodes\n\n"
        
        for j, ep in enumerate(book['episodes'], 1):
            content += f"{j}. [{ep['title']}]({ep['url']})\n"
        
        content += "\n---\n\n"
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Saved: {OUTPUT_FILE}")
    
    # Also save JSON version
    print(f"Saving {JSON_OUTPUT}...")
    with open(JSON_OUTPUT, 'w', encoding='utf-8') as f:
        json.dump(sorted_books, f, indent=2)
    
    print(f"Saved: {JSON_OUTPUT}")

def main():
    print("=" * 60)
    print("Pass 2: Process Saved Files")
    print("=" * 60)
    
    books, episodes = process_episodes()
    
    if not books:
        print("No data to process.")
        return
    
    create_masterlist(books, episodes)
    
    print("\n" + "=" * 60)
    print("Processing complete!")
    print(f"  Books: {len(books)}")
    print(f"  Episodes: {len(episodes)}")
    print(f"  Output: {OUTPUT_FILE}")
    print("=" * 60)

if __name__ == "__main__":
    main()