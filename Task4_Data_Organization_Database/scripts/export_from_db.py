"""Task 4B: the dashboard reads from the DATABASE. Queries the DB and writes website/data.js."""
import sqlite3, json
con = sqlite3.connect("../data/freshworks.db"); con.row_factory = sqlite3.Row
rows = lambda s: [dict(r) for r in con.execute(s)]
c = rows("SELECT * FROM company")[0]; meta = dict(con.execute("SELECT key,value FROM meta").fetchall())
company = {k: c[k] for k in ("name", "ticker", "founded", "hq", "origin", "website", "employees", "customers", "industry", "domain", "ipo")}
company["socials"] = {r["platform"]: r["url"] for r in con.execute("SELECT platform,url FROM social_links")}
people = [{"name": r["name"], "title": r["title"], "group": r["group_name"], "bg": r["background"], "summary": r["summary"], "joined_year": r["joined_year"] or "",
           "previous_companies": r["prev"] or "", "education": r["education"] or "", "source": r["source"], "linkedin_search": r["linkedin_search"],
           "bg_missing": bool(r["bg_missing"]), "missing_fields": r["missing_fields"]} for r in con.execute(
    "SELECT p.*, (SELECT group_concat(company_name,'; ') FROM (SELECT company_name FROM person_previous_companies WHERE person_id=p.id ORDER BY id)) AS prev FROM people p ORDER BY p.id")]
out = {"company": company, "people": people,
       "products": [[r["name"], r["category"]] for r in con.execute("SELECT name,category FROM products ORDER BY id")],
       "locations": [[r["name"], r["type"], r["country"], r["region"]] for r in con.execute("SELECT name,type,country,region FROM locations ORDER BY id")],
       "investors": [[r["name"], "Investor", r["notes"]] for r in con.execute("SELECT name,notes FROM investors ORDER BY id")],
       "acquisitions": [[r["name"], r["acquired_on"], r["area"], r["source"]] for r in con.execute("SELECT * FROM acquisitions ORDER BY id")],
       "funding": [[str(r["year"]), r["amount_usd_m"], r["round"]] for r in con.execute("SELECT * FROM funding_rounds ORDER BY year")],
       "quality": {"people": len(people), "missing_bg": sum(p["bg_missing"] for p in people), "scraped_at": meta["scraped_at"], "ai_ok": int(meta["ai_ok"]), "ai_bad": int(meta["ai_bad"])}}
open("../website/data.js", "w").write("window.DATA=" + json.dumps(out) + ";"); print("data.js written from database:", len(people), "people")
