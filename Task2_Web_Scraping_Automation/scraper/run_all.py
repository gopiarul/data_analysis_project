"""Task 2 entry point:  python run_all.py   (one command re-collects everything)."""
import json, logging, urllib.robotparser, urllib.parse
import scrape_leadership as L, sources_api as A
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s",
                    handlers=[logging.FileHandler("../data/scrape_log.txt"), logging.StreamHandler()])
log = logging.getLogger("run_all")

def allowed(url):
    root = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(url))
    rp = urllib.robotparser.RobotFileParser(root + "/robots.txt")
    try: rp.read(); return rp.can_fetch("*", url)
    except Exception: return True

STEPS = [("leadership", L.run, "raw_leadership.json"), ("wikipedia", A.wikipedia, "raw_wikipedia.json"), ("sec", A.sec, "raw_sec.json")]
if __name__ == "__main__":
    if not allowed(L.URL): log.error("robots.txt disallows %s", L.URL); raise SystemExit(1)
    for name, fn, out in STEPS:
        try:
            json.dump(fn(), open("../data/" + out, "w"), indent=2); log.info("saved %s", out)
        except Exception as e:
            log.error("%s failed: %s", name, e)             # one failure never stops the others
