#!/usr/bin/env python3
"""Create markdown files from manual scrape results"""

import json
import re
from pathlib import Path

def sanitize_filename(name):
    """Create a safe filename from a title"""
    name = re.sub(r'[^\w\s-]', '', name)
    name = name.strip().replace(' ', '-')
    name = re.sub(r'-+', '-', name)
    return name[:100]

def create_episode_markdown(episode, output_dir):
    """Create markdown file for episode"""
    safe_title = sanitize_filename(episode['title'])
    filename = output_dir / f"{safe_title}.md"
    
    content = f"# {episode['title']}\n\n"
    content += f"**Source:** {episode['url']}\n\n"
    
    # Metadata
    if episode.get('metadata'):
        metadata = episode['metadata']
        if metadata:
            content += "## Metadata\n\n"
            for key, value in metadata.items():
                if value:
                    content += f"- **{key.title()}:** {value}\n"
            content += "\n"
    
    # Description
    content += f"## Description\n\n{episode['description']}\n\n"
    
    # Books
    if episode['books']:
        content += f"## Recommended Books ({len(episode['books'])})\n\n"
        for i, book in enumerate(episode['books'], 1):
            content += f"{i}. **{book['title']}**"
            if book['author']:
                content += f" by {book['author']}"
            content += "\n"
            content += f"   - [Book Page]({book['url']})\n\n"
    else:
        content += "## Recommended Books\n\nNo books were recommended in this episode.\n"
    
    # Write file
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return safe_title

# Load results
with open('manual_scrape_results.json', 'r') as f:
    results = json.load(f)

# Create markdown files
episodes_dir = Path("episodes")
episodes_dir.mkdir(exist_ok=True)

print("=" * 60)
print("Creating Markdown Files for 11 Episodes")
print("=" * 60)

created_files = []
for i, episode in enumerate(results, 1):
    print(f"[{i}/{len(results)}] Creating: {episode['title'][:50]}...")
    safe_title = create_episode_markdown(episode, episodes_dir)
    created_files.append(safe_title)
    print(f"  ✓ Created: {safe_title}.md\n")

print("=" * 60)
print(f"Successfully created {len(created_files)} markdown files")
print("=" * 60)

# Update stats
try:
    with open('stats.json', 'r') as f:
        stats = json.load(f)
    stats['episodes_saved'] += len(created_files)
    stats['episodes_from_manual_scrape'] = len(created_files)
    with open('stats.json', 'w') as f:
        json.dump(stats, f, indent=2)
    print(f"\nUpdated stats.json: {stats['episodes_saved']} total episodes")
except:
    print("\nNote: Could not update stats.json")
