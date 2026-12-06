# Freshworks Company Intelligence Dashboard (Stage-X Space assessment)

**Live URL:** <add after deploy> | **Repo:** <add GitHub link>

## Structure
- `scraper/scrape_leadership.py` – requests + BeautifulSoup scraper (Playwright fallback) for freshworks.com/company/leadership
- `scraper/process_data.py` – pandas cleaning, dedupe, role categorisation, validation, missing-data report, summaries (optional Claude API)
- `data/` – `raw_leadership.json`, `seed_verified.json`, `people.csv`, `network.csv`, `products.csv`, `freshworks.json`
- `website/` – static dashboard (`index.html` + generated `data.js`, Chart.js)

## Run
```
pip install requests beautifulsoup4 pandas anthropic playwright
export CONTACT_EMAIL=you@example.com
cd scraper && playwright install chromium && python run_all.py && python process_data.py
cd ../website && python -m http.server
```

## Scraping & automation
`python run_all.py` is the single entry point. It:
1. checks `robots.txt` before touching the site;
2. **Leadership page** - Playwright opens a real browser, clicks every "Read more" button and captures each bio pop-up; BeautifulSoup parses names, titles, sections and social links. If Playwright is missing it falls back to plain `requests`;
3. **Wikipedia REST API** - company summary (CC BY-SA, attributed);
4. **SEC EDGAR API** - legal name, address, SIC industry code, exchange (official data, no scraping);
5. saves each source to `data/raw_*.json` and logs to `data/scrape_log.txt`; one failing source never stops the rest.
Then `python process_data.py` cleans, dedupes, categorises and rebuilds the CSV/JSON and dashboard data.

## AI integration and data processing (Task 3)
1. `ai_extract.py` sends each scraped bio / press-release text to Claude (or, with no API key, writes prompts you paste into any AI and saves the JSON reply).
2. **Grounding check:** every extracted fact must carry an exact quote that exists in the source text, and the value must appear inside that quote. Anything else is rejected, so the AI cannot add invented details.
3. `process_data.py` removes duplicates (exact and fuzzy), categorises people by role, flags titles needing review, merges only verified facts, writes `data/missing_report.csv`, and builds summaries from verified fields only.

## Database (Task 4)
`build_db.py` loads the cleaned data into a normalised SQLite database (`data/freshworks.db`, 11 tables, foreign keys, indexes); `database/schema_mysql.sql` is the same design for MySQL. `export_from_db.py` queries the database and generates `website/data.js`, so the dashboard is fed from the DB. `database/queries.sql` has 7 sample analytics queries. Table descriptions: `data/DATA_DICTIONARY.md`.
Full pipeline: `run_all.py` -> `ai_extract.py` -> `process_data.py` -> `build_db.py` -> `export_from_db.py`.

## Website (Task 6)
Static site in `website/` (no build step): sticky navigation with active-section highlight, hero timeline, KPI strip, searchable leadership cards with profile panel, network graph, 9 interactive charts, data-quality section, Power BI gallery (shows automatically when screenshots are in `website/assets/`), downloadable data in `website/downloads/`. Responsive down to mobile widths, dark theme, keyboard accessible.

## AI used
Claude for research assistance, code, role categorisation rules and (optionally via API) summaries constrained to verified fields. Every fact carries a source; unverified fields are flagged, never invented.

## Challenges
1. Leadership changes quickly (Girish's chairman exit, new CPTO) -> trusted the official page over aggregators.
2. Sources conflict (co-founder departure year) -> conflict recorded in the data.
3. LinkedIn blocks scraping -> profile search links only, no fabricated URLs.
4. Executive backgrounds missing -> flagged "needs verification".
