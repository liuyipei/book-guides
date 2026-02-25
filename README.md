# Book Guides - Podcast Book Recommendation Catalogues

This repository contains catalogues of book recommendations from various podcasts, with each podcast having its own dedicated folder and scraper.

## Structure

```
book-guides/
├── README.md                 # This file - overview of all catalogues
└── ezra-klein-show/        # Ezra Klein Show catalogue
    ├── README.md             # Ezra Klein-specific usage instructions
    ├── METHODOLOGY.md        # Ezra Klein scraping methodology and challenges
    ├── scrape_books.py       # Ezra Klein-specific scraper
    ├── SUMMARY.md            # Ezra Klein scraping results and findings
    ├── episodes/            # Episode markdown files (39 files)
    ├── books/               # Book markdown files (empty - see issues)
    ├── analysis/            # Analysis directory
    └── stats.json          # Scraping statistics
```

## Current Catalogues

### Ezra Klein Show

**Source:** [ezrakleinbooks.com](https://www.ezrakleinbooks.com/)

**Status:** Partially functional - see `ezra-klein-show/SUMMARY.md` for details

**Data:**
- 39 episode files scraped (78% success rate)
- Episode URLs are correct and verified
- Book extraction needs fixing (0 books extracted)
- See `ezra-klein-show/SUMMARY.md` for comprehensive analysis

**Usage:**
```bash
cd ezra-klein-show
python3 scrape_books.py  # Run scraper
```

**Documentation:**
- `ezra-klein-show/README.md` - How to use and update
- `ezra-klein-show/METHODOLOGY.md` - Methodology and challenges
- `ezra-klein-show/SUMMARY.md` - Results and known issues

## Adding New Podcasts

To add a new podcast book catalogue:

1. **Create a new folder** with podcast name
2. **Build a scraper** specific to that podcast's website
3. **Document methodology** and challenges
4. **Organize data** with consistent structure:
   ```
   new-podcast/
   ├── README.md          # Usage instructions
   ├── METHODOLOGY.md     # Scraping methodology
   ├── scrape_podcast.py  # Podcast-specific scraper
   ├── episodes/         # Episode markdown files
   ├── books/            # Book markdown files
   ├── analysis/         # Analysis directory
   └── stats.json        # Statistics
   ```

**Important:** Each podcast website has different HTML structure and organization, so scrapers are not generic. Each requires custom implementation.

## Notes

- Each scraper includes rate limiting to be respectful to servers
- All scrapers use Python 3 with `requests` and `BeautifulSoup4`
- Markdown files provide human-readable, searchable archives
- Documentation covers methodology, challenges, and known issues

## Contributing

To add support for a new podcast:
1. Create a new folder under `book-guides/`
2. Implement a scraper for that podcast's website
3. Test thoroughly and document all challenges
4. Follow the established folder structure pattern

## License

All scrapers and documentation are provided as-is for educational and personal use. Respect website terms of service and robots.txt when scraping.