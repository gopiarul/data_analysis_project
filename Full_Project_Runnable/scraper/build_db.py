"""Task 4A: load the cleaned dataset (data/freshworks.json) into a normalised SQLite database."""
import sqlite3, json, os
D = "../data"; DB = f"{D}/freshworks.db"
if os.path.exists(DB): os.remove(DB)
con = sqlite3.connect(DB); con.executescript(open("../database/schema_sqlite.sql").read())
j = json.load(open(f"{D}/freshworks.json")); c = j["company"]; q = j["quality"]
con.execute("INSERT INTO company(name,ticker,founded,hq,origin,website,industry,domain,employees,customers,ipo) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            [c[k] for k in ("name", "ticker", "founded", "hq", "origin", "website", "industry", "domain", "employees", "customers", "ipo")])
con.executemany("INSERT INTO social_links(platform,url) VALUES(?,?)", c["socials"].items())
con.executemany("INSERT INTO meta VALUES(?,?)", [("scraped_at", q["scraped_at"]), ("ai_ok", q["ai_ok"]), ("ai_bad", q["ai_bad"])])
rel = []
for p in j["people"]:
    cur = con.execute("INSERT INTO people(name,title,group_name,background,summary,joined_year,education,source,linkedin_search,bg_missing,missing_fields) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        [p["name"], p["title"], p["group"], p["bg"], p["summary"], p["joined_year"] or None, p["education"], p["source"], p["linkedin_search"], int(p["bg_missing"]), p["missing_fields"]])
    for comp in filter(None, p["previous_companies"].split("; ")):
        con.execute("INSERT INTO person_previous_companies(person_id,company_name) VALUES(?,?)", (cur.lastrowid, comp)); rel.append((p["name"], "previously_at", comp, ""))
    kind = {"Founders": "co_founded", "Board of Directors": "board_member"}.get(p["group"], "executive_at")
    rel.append((p["name"], kind, "Freshworks", p["title"]))
con.executemany("INSERT INTO products(name,category) VALUES(?,?)", j["products"])
con.executemany("INSERT INTO locations(name,type,country,region) VALUES(?,?,?,?)", j["locations"])
con.executemany("INSERT INTO investors(name,notes) VALUES(?,?)", [(i[0], i[2]) for i in j["investors"]])
con.executemany("INSERT INTO acquisitions(name,acquired_on,area,source) VALUES(?,?,?,?)", j["acquisitions"])
con.executemany("INSERT INTO funding_rounds(year,round,amount_usd_m) VALUES(?,?,?)", [(int(y), r, a) for y, a, r in j["funding"]])
rel += [(i[0], "invested_in", "Freshworks", i[2]) for i in j["investors"]] + [("Freshworks", "acquired", a[0], f"{a[2]} ({a[1]})") for a in j["acquisitions"]]
con.executemany("INSERT INTO relationships(source_entity,relation,target_entity,detail) VALUES(?,?,?,?)", rel)
con.commit(); print({t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("people", "person_previous_companies", "products", "investors", "acquisitions", "funding_rounds", "relationships")})
