# Two-Pass Scraping Guide

## Overview

This two-pass approach separates scraping from processing for better reliability and debugging.

## Quick Start

```bash
cd /Users/yiliu/repos/book-guides/ezra-klein-show

# Pass 1: Scrape (takes ~2-3 minutes)
python3 pass1_scrape.py

# Pass 2: Process (takes ~5 seconds)
python3 pass2_process.py
```

## Pass 1: Scraping (`pass1_scrape.py`)

### What It Does
- Finds all 50 episode URLs
- Scrapes each episode page
- Saves raw HTML for manual inspection
- Extracts metadata (title, books)
- Shows progress bar with tqdm

### Output Files
```
raw_data/
├── episodes_list.json      # All scraped data
├── failed_urls.json       # URLs that failed to scrape
└── *.html                # Raw HTML files (50 files)
```

### Manual Fallback Options for Pass 1

If scraping fails:

**Option 1: Retry Failed URLs**
```bash
# Check failed URLs
cat raw_data/failed_urls.json

# Re-run scraper - it will skip already-scraped episodes
python3 pass1_scrape.py
```

**Option 2: Manual Entry**
```bash
# Create raw_data/episodes_list.json manually
# Format:
[
  {
    "title": "Episode Title",
    "url": "https://www.ezrakleinbooks.com/episode/slug/",
    "description": "",
    "books": [
      {
        "title": "Book Title",
        "url": "https://www.ezrakleinbooks.com/book/slug/"
      }
    ],
    "html_file": "raw_data/slug.html"
  }
]
```

**Option 3: Use Existing Data**
We already have 66 books from 11 episodes in `manual_scrape_results.json`:
```bash
# Convert to expected format
cp manual_scrape_results.json raw_data/episodes_list.json
```

**Option 4: Browser Developer Tools**
1. Open episode in browser
2. Right-click → Inspect → Copy HTML
3. Save to `raw_data/episode-slug.html`
4. Manually extract data from HTML

## Pass 2: Processing (`pass2_process.py`)

### What It Does
- Reads saved episode data
- Groups books by recommendation count
- Creates masterlist markdown
- Saves JSON version

### Output Files
```
BOOK_MASTERLIST.md          # Human-readable masterlist
book_masterlist.json        # Machine-readable data
```

### Manual Fallback Options for Pass 2

If processing fails or you want to customize:

**Option 1: Edit JSON Directly**
```bash
# Edit the masterlist
vim book_masterlist.json

# Regenerate markdown
python3 pass2_process.py
```

**Option 2: Create Markdown Manually**
```markdown
# Ezra Klein Show - Book Masterlist

## 1. Book Title
**Recommended in 5 episode(s)**

**Book Page:** https://www.ezrakleinbooks.com/book/slug/

### Episodes
1. [Episode Title](https://www.ezrakleinbooks.com/episode/slug/)
2. [Another Episode](https://www.ezrakleinbooks.com/episode/slug/)
...
```

**Option 3: Filter or Sort**
Edit `pass2_process.py` to:
- Only show books with >5 recommendations
- Sort alphabetically instead of by count
- Include author names (if available)

## Troubleshooting

### Pass 1 Issues

**Problem: "Connection timeout"**
```bash
# Solution: Increase timeout in pass1_scrape.py
# Change: response = requests.get(url, timeout=10)
# To:     response = requests.get(url, timeout=30)
```

**Problem: Rate limited by server**
```bash
# Solution: Increase delay in pass1_scrape.py
# Change: time.sleep(0.5)
# To:     time.sleep(1.0)
```

**Problem: "Module not found: tqdm"**
```bash
# Solution: Install tqdm
pip install tqdm

# Or remove tqdm from import and use print() instead
```

### Pass 2 Issues

**Problem: "No data to process"**
```bash
# Check if file exists
ls -la raw_data/episodes_list.json

# If missing, run pass1_scrape.py first
python3 pass1_scrape.py
```

**Problem: JSON parse error**
```bash
# Validate JSON
python3 -m json.tool raw_data/episodes_list.json

# If invalid, edit and fix manually
vim raw_data/episodes_list.json
```

## Best Practices

1. **Always inspect failed_urls.json** - Check why scraping failed
2. **Keep raw HTML files** - Useful for debugging and manual extraction
3. **Version control your data** - Commit JSON and MD files to git
4. **Run pass1 infrequently** - Only when data is stale
5. **Run pass2 frequently** - Re-process with different sorting/filtering

## Advanced Usage

### Scrape Only New Episodes
```bash
# Edit pass1_scrape.py to check existing files
if html_file.exists():
    print(f"  Skipping (already exists)")
    continue
```

### Parallel Scraping (Faster)
```bash
# Use multiprocessing (advanced)
# Edit pass1_scrape.py to use Pool.map()
```

### Extract Author Names
```bash
# Scrape individual book pages for authors
# Create pass3_scrape_books.py
```

## File Locations

```
/Users/yiliu/repos/book-guides/ezra-klein-show/
├── pass1_scrape.py              # Scraping script
├── pass2_process.py             # Processing script
├── raw_data/                   # Scraped data
│   ├── episodes_list.json
│   ├── failed_urls.json
│   └── *.html
├── BOOK_MASTERLIST.md           # Final output
└── book_masterlist.json         # Final JSON
```

## Next Steps

After running both passes:
1. Review `BOOK_MASTERLIST.md`
2. Check for missing data in `failed_urls.json`
3. Manually add any missing entries
4. Commit to version control

---

**Last Updated:** February 24, 2026