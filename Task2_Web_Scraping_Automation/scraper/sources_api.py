"""Collectors 2-3: public APIs (no scraping needed).
Set CONTACT_EMAIL in your environment - SEC asks API users to identify themselves."""
import os, time, requests
H = {"User-Agent": f"StageXAssessment/1.0 ({os.getenv('CONTACT_EMAIL', 'set-CONTACT_EMAIL')})"}

def wikipedia(title="Freshworks"):
    j = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}", headers=H, timeout=30).json()
    return {"title": j.get("title"), "description": j.get("description"), "extract": j.get("extract"),
            "url": j.get("content_urls", {}).get("desktop", {}).get("page"), "license": "CC BY-SA (Wikipedia)"}

def sec(ticker="FRSH"):
    """SEC EDGAR: official legal name, address, SIC industry code, exchange."""
    tickers = requests.get("https://www.sec.gov/files/company_tickers.json", headers=H, timeout=30).json()
    cik = next(v["cik_str"] for v in tickers.values() if v["ticker"] == ticker)
    time.sleep(0.3)                                           # stay well under SEC's 10 req/s limit
    s = requests.get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json", headers=H, timeout=30).json()
    return {k: s.get(k) for k in ("cik", "name", "tickers", "exchanges", "sic", "sicDescription",
                                  "fiscalYearEnd", "stateOfIncorporation", "addresses", "website", "phone")}
