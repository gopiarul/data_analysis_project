"""Collector 1: Freshworks leadership page (executives, board, bios, social links).
Step 1 plain HTTP + BeautifulSoup. Step 2 Playwright browser automation clicks every
'Read more' button to capture bios (they are not in the static HTML)."""
import logging, datetime, requests
from bs4 import BeautifulSoup
log = logging.getLogger("leadership")
URL = "https://www.freshworks.com/company/leadership/"
HEAD = {"User-Agent": "Mozilla/5.0 (StageXAssessment research bot)"}
SECTIONS = ("Executive team", "Board of directors")

def parse(html):
    soup, section, people = BeautifulSoup(html, "html.parser"), None, []
    for tag in soup.find_all(["h2", "h3"]):
        text = tag.get_text(" ", strip=True)
        if tag.name == "h2":
            section = text; continue
        if section not in SECTIONS:
            continue
        # title = first non-empty text after the name that is not the 'Read more' label
        title = tag.find_next(string=lambda s: s.strip() and s.strip() not in (text, "Read more"))
        people.append({"name": text, "title": (title or "").strip(), "section": section})
    socials = sorted({a["href"] for a in soup.find_all("a", href=True)
                      if any(s in a["href"] for s in ("linkedin.com", "twitter.com", "facebook.com", "youtube.com"))})
    return people, socials

def fetch_with_bios():
    """Browser automation: open page, click each 'Read more', read the pop-up text.
    Selectors may need tuning after inspecting the live page in DevTools."""
    from playwright.sync_api import sync_playwright      # pip install playwright && playwright install chromium
    bios = {}
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto(URL, wait_until="networkidle")
        html = pg.content()
        for btn in pg.get_by_text("Read more", exact=True).all():
            try:
                name = btn.locator("xpath=ancestor::*[.//h3][1]").locator("h3").first.inner_text().strip()
                btn.click(); pg.wait_for_timeout(600)
                dlg = pg.locator("[role=dialog]").first
                bios[name] = dlg.inner_text().strip() if dlg.count() else ""
                pg.keyboard.press("Escape")
            except Exception as e:
                log.warning("bio click failed: %s", e)
        b.close()
    return html, bios

def run():
    bios = {}
    try:
        html, bios = fetch_with_bios()
    except Exception as e:                                   # Playwright missing -> static fallback
        log.warning("Playwright unavailable (%s); using plain HTTP, no bios", e)
        html = requests.get(URL, headers=HEAD, timeout=30).text
    people, socials = parse(html)
    for p in people:
        if bios.get(p["name"]): p["bio"] = bios[p["name"]]
    log.info("%d people, %d bios, %d social links", len(people), len(bios), len(socials))
    return {"source": URL, "scraped_at": datetime.datetime.utcnow().isoformat() + "Z",
            "people": people, "socials": socials}
