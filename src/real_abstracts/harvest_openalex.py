"""Harvest real journal abstracts per chemistry from OpenAlex (selection rule: selection_rule.md)."""
import os, sys, re, time, json
import certifi; os.environ['SSL_CERT_FILE'] = certifi.where()
import requests
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import chem_patterns_abstracts as cp

QUERIES = {
 "VRLA": '"valve-regulated lead-acid" OR "valve regulated lead acid" OR VRLA',
 "PbC": '"lead-carbon" OR "lead carbon" OR UltraBattery',
 "NiCd": '"nickel-cadmium" OR "Ni-Cd" OR NiCd',
 "NiMH": '"nickel-metal hydride" OR "nickel metal hydride" OR "Ni-MH" OR NiMH',
 "NiFe": '"nickel-iron battery" OR "nickel-iron batteries" OR "Ni-Fe battery" OR "Ni-Fe batteries" OR "iron-nickel battery"',
 "NiZn": '"nickel-zinc battery" OR "nickel-zinc batteries" OR "Ni-Zn battery" OR "Ni-Zn batteries" OR "zinc-nickel battery"',
 "ZnAir": '"zinc-air" OR "Zn-air"',
 "ZEBRA": '"sodium-nickel chloride" OR "sodium nickel chloride" OR "ZEBRA battery" OR "sodium metal halide"',
 "NaS": '"sodium-sulfur battery" OR "sodium-sulfur batteries" OR "sodium sulphur battery" OR "Na-S battery" OR "Na-S batteries"',
 "NaIon": '"sodium-ion battery" OR "sodium-ion batteries" OR "Na-ion battery" OR "Na-ion batteries"',
 "VRFB": '"vanadium redox flow" OR "all-vanadium" OR VRFB',
 "ZnBr": '"zinc-bromine" OR "zinc bromine" OR "Zn-Br"',
 "LiPo": '"lithium polymer battery" OR "lithium-polymer battery" OR "lithium polymer batteries" OR "lithium-ion polymer" OR "Li-polymer" OR LiPo',
 "LFP": 'LiFePO4 OR "lithium iron phosphate"',
 "LMFP": '"lithium manganese iron phosphate" OR "manganese iron phosphate" OR LMFP OR LiMnFePO4 OR LiMn1-xFexPO4',
 "LMO": 'LiMn2O4 OR "lithium manganese oxide" OR "spinel lithium manganese"',
 "LCO": 'LiCoO2 OR "lithium cobalt oxide"',
 "NMC": 'NMC OR NCM OR "nickel manganese cobalt" OR "nickel cobalt manganese" OR LiNi1/3Co1/3Mn1/3O2',
 "NMC811": 'NMC811 OR NCM811 OR "Ni-rich NCM" OR "Ni-rich NMC" OR "nickel-rich NMC" OR "nickel-rich NCM" OR "high-nickel NCM" OR LiNi0.8Co0.1Mn0.1O2',
 "NCA": 'NCA OR "nickel cobalt aluminum" OR "nickel cobalt aluminium" OR LiNi0.8Co0.15Al0.05O2',
 "LTO": 'Li4Ti5O12 OR "lithium titanate"',
 "SiAnode": '"silicon anode" OR "silicon anodes" OR "Si anode" OR "Si anodes" OR "silicon-based anode" OR "silicon negative electrode"',
 "LiS": '"lithium-sulfur" OR "lithium sulfur" OR "Li-S battery" OR "Li-S batteries" OR "lithium sulphur"',
 "SSB": '"all-solid-state battery" OR "all-solid-state batteries" OR "solid-state lithium battery" OR "solid-state battery" OR "solid-state batteries"',
}
BASE = "https://api.openalex.org/works"
FIX = "type:article,language:en,has_abstract:true,publication_year:2010-2025,primary_location.source.type:journal"
MAX_SCAN, KEEP = 1000, 20
# (d) battery context (added after inspecting the first run: Ni-Cd ferrites/alloys, a Mars Mn-Fe phosphate paper passed (a)-(c))
BATT = re.compile(r"\bbatter(?:y|ies)\b|\baccumulators?\b|\bcathodes?\b|\banodes?\b|energy[-\s]storage|\bultrabatter", re.I)

def params(q, cursor="*", per_page=200):
    return {"filter": f"{FIX},title.search:{q}", "sort": "relevance_score:desc", "per-page": per_page,
            "cursor": cursor, "api_key": os.environ["OPENALEX_API_KEY"],
            "select": "id,doi,title,publication_year,primary_location,abstract_inverted_index,relevance_score"}

def get(p):
    for k in range(5):
        r = requests.get(BASE, params=p, timeout=60)
        if r.status_code == 200: return r.json()
        time.sleep(2 * (k + 1))
    r.raise_for_status()

def abstract(inv):
    if not inv: return ""
    pos = sorted((i, w) for w, ii in inv.items() for i in ii)
    return " ".join(w for _, w in pos)

def norm_title(t): return re.sub(r"[^a-z0-9]", "", (t or "").lower())

def harvest():
    rows, stats, seen_doi, seen_t = [], {}, set(), set()
    for c in cp.CHEMS:
        q = QUERIES[c]; st = dict(concept=c, query=q, scanned=0, short=0, not_target=0, not_exclusive=0, no_battery_context=0,
                                  no_doi=0, dup=0, kept=0); cur = "*"
        while st["kept"] < KEEP and st["scanned"] < MAX_SCAN and cur:
            js = get(params(q, cur)); st.setdefault("total_hits", js["meta"]["count"])
            cur = js["meta"].get("next_cursor")
            if not js["results"]: break
            for w in js["results"]:
                if st["kept"] >= KEEP or st["scanned"] >= MAX_SCAN: break
                st["scanned"] += 1
                ab = abstract(w.get("abstract_inverted_index")); t = w.get("title") or ""
                n = len(ab.split())
                if n < 80: st["short"] += 1; continue
                nm = cp.classify(t, ab)
                if c not in nm: st["not_target"] += 1; continue
                if set(nm) != {c}: st["not_exclusive"] += 1; continue
                if not BATT.search(cp.normalise(t) + " " + cp.normalise(ab)): st["no_battery_context"] += 1; continue
                doi = (w.get("doi") or "").lower().replace("https://doi.org/", "")
                if not doi: st["no_doi"] += 1; continue
                if doi in seen_doi or norm_title(t) in seen_t: st["dup"] += 1; continue
                seen_doi.add(doi); seen_t.add(norm_title(t)); st["kept"] += 1
                src = ((w.get("primary_location") or {}).get("source") or {})
                rows.append(dict(concept=c, openalex_id=w["id"].split("/")[-1], doi=doi, year=w.get("publication_year"),
                                 venue=src.get("display_name"), title=t, abstract=ab, n_words=n, query=q,
                                 rank_scanned=st["scanned"]))
        stats[c] = st; print(c, st["total_hits"] if "total_hits" in st else 0, st["scanned"], st["kept"], flush=True)
    return rows, stats

if __name__ == "__main__":
    import pandas as pd
    rows, stats = harvest()
    pd.DataFrame(rows).to_csv("real_abstracts_raw.csv", index=False)
    pd.DataFrame(stats.values()).to_csv("real_abstracts_selection_counts.csv", index=False)
