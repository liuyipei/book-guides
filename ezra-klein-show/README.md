# Ezra Klein Show Book Recommendations

This repository contains a catalogue of all books recommended on The Ezra Klein Show podcast, sourced from [ezrakleinbooks.com](https://www.ezrakleinbooks.com/).

## Structure

```
book-guides/
├── README.md
├── METHODOLOGY.md
├── scrape_books.py
└── ezra-klein-show/
    ├── episodes/          # Episode-specific markdown files with book recommendations
    ├── books/             # Individual markdown files for each book
    ├── analysis/          # Analytical summaries and statistics
    └── stats.json        # Raw data export from the website
```

## Data Sources

All data is sourced from [ezrakleinbooks.com](https://www.ezrakleinbooks.com/), a curated database of book recommendations from The Ezra Klein Show.

## Last Updated

February 24, 2026

## Contents

### Episodes (`ezra-klein-show/episodes/`)
Each episode markdown file contains:
- Episode title and source URL
- Episode description
- List of all books recommended in that episode
- Links to individual book pages

### Books (`ezra-klein-show/books/`)
Each book markdown file contains:
- Book title, author, and source URL
- Book description
- Number of times recommended across episodes
- Links to all episodes where this book was recommended

## How to Update

Run the scraper to fetch the latest data:

```bash
cd /Users/yiliu/repos/book-guides
python3 scrape_books.py
```

The scraper will:
1. Fetch all episodes from ezrakleinbooks.com
2. Extract episode details and recommended books
3. Save episode markdown files
4. Scrape each individual book page
5. Save book markdown files
6. Generate statistics

**Note:** The scraper includes a 1-second delay between requests to be respectful of the server.
