"""Tasks 3B + 4: dedupe, categorise, validate, merge verified AI facts, find gaps, summarise.
Run order: run_all.py -> ai_extract.py -> process_data.py"""
import json, re, os, logging, difflib, pandas as pd
from urllib.parse import quote
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s"); log = logging.getLogger("process")
raw = json.load(open("../data/raw_leadership.json")); seed = json.load(open("../data/seed_verified.json"))
ai = json.load(open("../data/ai_extracted.json")) if os.path.exists("../data/ai_extracted.json") else {"people": {}, "rejected": [], "verified_facts": 0}

RULES = [(r"financial|operating", "Finance & Operations"), (r"technology|product", "Technology & Product"),
         (r"marketing|revenue", "Go-to-Market"), (r"people|legal|strategy", "Corporate Functions")]
def categorise(row):
    if row["section"] == "Board of directors": return "Board of Directors"
    t = row["title"].lower()
    if re.match(r"ceo|chief executive", t): return "Executive Leadership"
    for pat, cat in RULES:
        if re.search(pat, t): return cat
    return "Other (review)"
norm = lambda s: re.sub(r"[^a-z ]", "", s.lower()).strip()

# 1. dedupe: exact + fuzzy (typos, middle initials)
rows, kept = [], []
for r in raw["people"]:
    n = norm(r["name"])
    if any(difflib.SequenceMatcher(None, n, k).ratio() >= 0.92 for k in kept):
        log.info("duplicate removed: %s", r["name"]); continue
    kept.append(n); rows.append(r)
df = pd.DataFrame(rows)
f = pd.DataFrame(seed["founders"]).rename(columns={"src": "source"})
df = pd.concat([df, f[~f["name"].map(norm).isin(kept)]], ignore_index=True)

# 2. categorise + validate
df["group"] = df["group"].fillna(df.apply(categorise, axis=1)) if "group" in df else df.apply(categorise, axis=1)
for _, r in df[(df["title"].str.strip() == "") | (df["group"] == "Other (review)")].iterrows(): log.warning("needs manual review: %s", r["name"])

# 3. merge facts: curated seed, scraped bios, AI facts that passed the grounding check
df["bg"] = df["name"].map(lambda n: seed["people"].get(n, {}).get("bg"))
if "bio" in df: df["bg"] = df["bg"].fillna(df["bio"])
df["source"] = df["name"].map(lambda n: ai["people"].get(n, {}).get("source") or seed["people"].get(n, {}).get("src", "freshworks.com/company/leadership")).where(df.get("source").isna() if "source" in df else True, df.get("source"))
g = lambda n, k: ai["people"].get(n, {}).get(k)
df["joined_year"] = df["name"].map(lambda n: g(n, "joined_year") or "")
df["previous_companies"] = df["name"].map(lambda n: "; ".join(g(n, "previous_companies") or []))
df["education"] = df["name"].map(lambda n: "; ".join(g(n, "education") or []))
df["bg"] = df.apply(lambda r: r["bg"] if isinstance(r["bg"], str) else ("Previously at " + r["previous_companies"] + "." if r["previous_companies"] else None), axis=1)
df["bg_missing"] = df["bg"].isna(); df["bg"] = df["bg"].fillna("Background not yet verified from a public source")
df["linkedin_search"] = df["name"].map(lambda n: "https://www.linkedin.com/search/results/people/?keywords=" + quote(n + " Freshworks"))

# 4. missing-information report
def gaps(r):
    m = [c for c, lab in (("bg_missing", "background"), ("previous_companies", "previous companies"), ("education", "education")) if (r[c] if c == "bg_missing" else not r[c])]
    return "; ".join(m + ["verified LinkedIn URL"])
df["missing_fields"] = df.apply(gaps, axis=1)
df[["name", "title", "missing_fields"]].to_csv("../data/missing_report.csv", index=False)

# 5. summaries use verified fields only
def summary(r):
    s = f'{r["name"]} is {r["title"]} at Freshworks.'
    if r["joined_year"]: s += f' Joined in {int(r["joined_year"])}.'
    if r["previous_companies"]: s += " Previously at " + ", ".join(r["previous_companies"].split("; ")[:3]) + "."
    return s
df["summary"] = df.apply(summary, axis=1)
if os.getenv("ANTHROPIC_API_KEY"):
    import anthropic; c = anthropic.Anthropic()
    def smart(r):
        m = c.messages.create(model="claude-sonnet-4-6", max_tokens=120, messages=[{"role": "user", "content":
            f"Write 1-2 factual sentences using ONLY these facts, add nothing: {r['name']}, {r['title']}, joined {r['joined_year']}, previously {r['previous_companies']}, education {r['education']}"}])
        return m.content[0].text
    df["summary"] = df.apply(smart, axis=1)

cols = ["name", "title", "group", "bg", "summary", "joined_year", "previous_companies", "education", "source", "linkedin_search", "bg_missing", "missing_fields"]
df[cols].to_csv("../data/people.csv", index=False)
pd.DataFrame([{"entity": n, "type": t, "detail": d} for n, t, d in seed["investors"]] + [{"entity": n, "type": "Acquisition", "detail": f"{d} ({dt}); source: {s}"} for n, dt, d, s in seed["acquisitions"]]).to_csv("../data/network.csv", index=False)
pd.DataFrame(seed["products"], columns=["product", "category"]).to_csv("../data/products.csv", index=False)
out = {"company": seed["company"], "people": json.loads(df[cols].to_json(orient="records")), "products": seed["products"], "locations": seed["locations"],
       "investors": seed["investors"], "acquisitions": seed["acquisitions"], "funding": seed["funding"],
       "quality": {"people": len(df), "missing_bg": int(df["bg_missing"].sum()), "scraped_at": raw["scraped_at"], "ai_ok": ai["verified_facts"], "ai_bad": len(ai["rejected"])}}
json.dump(out, open("../data/freshworks.json", "w"), indent=1); open("../website/data.js", "w").write("window.DATA=" + json.dumps(out) + ";")
print(df.groupby("group").size().to_string()); print("missing backgrounds:", out["quality"]["missing_bg"], "of", len(df), "| AI facts verified:", ai["verified_facts"], "rejected:", len(ai["rejected"]))
