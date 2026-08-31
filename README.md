# Job Listings Web Scraper

An automated web scraper for job listings.

## Installation

1. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run scraper:
```bash
python job_scraper.py
```

## Output Files

- `output/jobs.json` - Job data in JSON
- `output/jobs.csv` - Job data in CSV
- `output/report.txt` - Analytics report

## Features

- Web scraping with BeautifulSoup
- Error handling & retry logic
- Rate limiting
- CSV & JSON export
- Analytics report generation