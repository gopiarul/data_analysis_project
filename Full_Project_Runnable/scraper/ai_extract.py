"""Task 3A - AI extraction with a grounding check.
Input : data/unstructured/*.txt  (scraped bios / press-release notes; line1 NAME, line2 SOURCE, rest = text)
Mode A: ANTHROPIC_API_KEY set -> Claude is called for each person.
Mode B: no key -> prompts are written to data/prompts/; paste any AI's JSON reply into data/ai_manual/<slug>.json.
Both modes go through the SAME verification: a fact is kept only if its quoted evidence appears in the source
text AND the value appears inside that evidence. Anything else is rejected (anti-hallucination)."""
import os, re, json, glob
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
ALLOWED = {"joined_year", "previous_companies", "education"}
norm = lambda s: re.sub(r"\s+", " ", str(s)).strip().lower()
PROMPT = """Extract facts about {name} using ONLY the TEXT below. Reply with a JSON list only, e.g.
[{{"field":"previous_companies","value":"Dropbox","evidence":"exact words copied from the text"}}]
Allowed fields: joined_year (number), previous_companies (one company per item), education (one degree/school per item).
Rules: copy evidence exactly from the text; the value must appear inside the evidence; if unknown, return nothing; never guess.
TEXT: {text}"""

def ask_claude(prompt):
    import anthropic
    m = anthropic.Anthropic().messages.create(model="claude-sonnet-4-6", max_tokens=800,
        messages=[{"role": "user", "content": prompt}])
    return json.loads(m.content[0].text.strip().strip("`").removeprefix("json"))

def verify(items, text):
    ok, bad = [], []
    for it in items:
        if it.get("field") not in ALLOWED: bad.append((it, "field not allowed"))
        elif norm(it.get("evidence", "")) not in norm(text): bad.append((it, "evidence not found in source"))
        elif norm(it.get("value", "")) not in norm(it["evidence"]): bad.append((it, "value not in evidence"))
        else: ok.append(it)
    return ok, bad

def run():
    out, rejected, todo = {}, [], []
    for path in sorted(glob.glob(f"{D}/unstructured/*.txt")):
        lines = open(path).read().splitlines(); name = lines[0][5:].strip(); src = lines[1][7:].strip(); text = " ".join(lines[2:])
        slug = os.path.basename(path)[:-4]; manual = f"{D}/ai_manual/{slug}.json"
        if os.getenv("ANTHROPIC_API_KEY"): items = ask_claude(PROMPT.format(name=name, text=text))
        elif os.path.exists(manual): items = json.load(open(manual))
        else:
            open(f"{D}/prompts/{slug}.txt", "w").write(PROMPT.format(name=name, text=text)); todo.append(slug); continue
        ok, bad = verify(items, text)
        rec = {"joined_year": None, "previous_companies": [], "education": [], "source": src}
        for it in ok:
            if it["field"] == "joined_year": rec["joined_year"] = int(it["value"])
            else: rec[it["field"]].append(it["value"])
        out[name] = rec; rejected += [{"name": name, "item": b, "reason": r} for b, r in bad]
    json.dump({"people": out, "rejected": rejected, "verified_facts": sum(len(v["previous_companies"]) + len(v["education"]) + (v["joined_year"] is not None) for v in out.values())},
              open(f"{D}/ai_extracted.json", "w"), indent=2)
    print(f"{len(out)} people extracted, {len(rejected)} facts rejected, {len(todo)} waiting for AI reply (see data/prompts)")
if __name__ == "__main__": run()
