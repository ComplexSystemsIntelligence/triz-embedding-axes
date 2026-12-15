"""Generate technology cards with Gemini; one card per design row; leakage-checked."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))

import os, re, json, certifi, concurrent.futures as cf
os.environ["SSL_CERT_FILE"] = certifi.where()
from google import genai
from google.genai import types
from design import CONCEPTS, APPS, DUTY, FOCUS, design_rows

MODEL = "gemini-2.5-flash"
OUT = "data/cards.jsonl"

FORBIDDEN = [r"\d", r"energy[- ]density", r"specific energy", r"gravimetric", r"volumetric",
             r"\bk?wh\b", r"\bmah\b", r"cycle[- ]life", r"number of cycles", r"cycle count",
             r"life ?span", r"service life", r"long[- ]li(fe|ved)", r"longevity", r"durab",
             r"\bcosts?\b", r"cheap", r"expensive", r"\bprice", r"afford", r"lightweight", r"\bheavy\b(?![- ](duty|gauge|terminal|copper|tie|lifting))"]
FORB_RE = re.compile("|".join(FORBIDDEN), re.I)

RULES = """Strict rules:
- Do NOT mention energy density, specific energy, weight or lightness, power density, cycle life, number of cycles, lifetime, lifespan, durability, longevity, cost or price.
- Do NOT use any digits or numeric values (no voltages, temperatures, percentages, years, capacities).
- Describe only realistic engineering practice for this combination: cell format, integration, charging regime, thermal management, monitoring, protection, maintenance, operating conditions.
- Do not rank or compare the chemistry with other chemistries.
- Name the chemistry explicitly (in the first sentence, or in the Chemistry field).
- Output only the card, no title line, no markdown emphasis."""

def prompt(r):
    chem = CONCEPTS[r["concept"]][0]
    head = (f"Write a short technology card describing a battery system.\n"
            f"Chemistry: {chem}.\nApplication: {APPS[r['app']]}.\nDuty profile: {DUTY[r['duty']]}.\n"
            f"Emphasis: {FOCUS[r['focus']]}.\n")
    if r["style"] == "S1":
        fmt = "Format: one narrative paragraph of 80 to 120 words written in plain engineering prose."
    else:
        fmt = ("Format: a specification-style list of eight to ten lines, each 'Field: value', "
               "with short telegraphic values (fields such as Chemistry, Application, Duty profile, Cell format, "
               "Pack integration, Thermal management, Charging regime, Monitoring and protection, Maintenance, Operating notes).")
    return head + fmt + "\n" + RULES

def gen(client, r, tries=8):
    last = None
    for t in range(tries):
        resp = client.models.generate_content(
            model=MODEL, contents=prompt(r),
            config=types.GenerateContentConfig(temperature=1.0, seed=1000 + t,
                thinking_config=types.ThinkingConfig(thinking_budget=0),
                http_options=types.HttpOptions(timeout=90000)))
        txt = (resp.text or "").strip()
        last = txt
        if txt and not FORB_RE.search(txt):
            return dict(r, text=txt, attempts=t + 1, model=MODEL, leak_free=True)
    return dict(r, text=last, attempts=tries, model=MODEL, leak_free=False)

if __name__ == "__main__":
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    done = set()
    if os.path.exists(OUT):
        done = {json.loads(l)["card_id"] for l in open(OUT)}
    rows = [r for r in design_rows() if r["card_id"] not in done]
    with open(OUT, "a") as f, cf.ThreadPoolExecutor(8) as ex:
        futs = {ex.submit(gen, client, r): r for r in rows}
        for fu in cf.as_completed(futs):
            try:
                f.write(json.dumps(fu.result()) + "\n"); f.flush()
            except Exception as e:
                print("ERR", futs[fu]["card_id"], repr(e)[:200])
    print("total", sum(1 for _ in open(OUT)))
