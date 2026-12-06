Task 2 - Web Scraping and Automation

run_all.py is the single entry point: it checks robots.txt, then runs three collectors.
 1. scrape_leadership.py : Playwright + BeautifulSoup on freshworks.com/company/leadership (clicks 'Read more' for bios)
 2. sources_api.py       : Wikipedia REST API and SEC EDGAR API
Results are saved as data/raw_*.json with a log file.

To run (needs the Full_Project_Runnable folder so relative paths work):
  pip install -r requirements.txt
  playwright install chromium
  set CONTACT_EMAIL=you@example.com
  cd scraper && python run_all.py

Note: output_samples/raw_leadership.json was captured from the live page by hand. Re-run the scraper on your own machine to regenerate it and record the demo.
