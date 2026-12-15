"""Annotate each real abstract with application context and level using claude-sonnet-5-5 (no temperature: not settable)."""
import os, json, re, certifi, concurrent.futures as cf
os.environ['SSL_CERT_FILE'] = certifi.where()
import anthropic, pandas as pd

MODEL = "claude-sonnet-5-5"
APPS = ["CE", "EV", "GRID", "UPS", "TOOLS", "unspecified"]
LEVELS = ["material", "cell", "system/pack", "review/other"]
PROMPT = """You label a scientific abstract about a battery technology.

Return JSON only: {{"app": <one of CE, EV, GRID, UPS, TOOLS, unspecified>, "level": <one of material, cell, system/pack, review/other>}}

app = the application context the abstract states or clearly targets:
- CE: consumer/portable electronics, wearables, flexible or micro devices, implantables, small portable equipment
- EV: electric, hybrid or start-stop vehicles, automotive, e-bikes, other traction/transport (incl. aircraft, ships)
- GRID: stationary/grid-scale storage, renewable (PV/wind) integration, peak shaving, frequency regulation, microgrids, "large-scale energy storage"
- UPS: backup/standby power, uninterruptible power supply, telecom or data-centre backup
- TOOLS: power tools
- unspecified: no application named, or only generic phrases ("energy storage devices", "lithium-ion batteries", "rechargeable batteries")
If several applications are listed only as generic motivation, take the first one listed; if one is the actual test case or target, take that one.

level = the level at which the work is done:
- material: synthesis, doping, coating, structure or properties of an electrode/electrolyte/separator material, half-cell tests of a material, computational materials study
- cell: full-cell or single-cell behaviour, cell design, degradation/ageing, safety or thermal behaviour of a cell, cell modelling, state estimation of a cell
- system/pack: module, pack, battery management system, balancing, power electronics/chargers, storage-system integration, field or grid operation
- review/other: reviews, perspectives, recycling and recovery, life-cycle assessment, economics, patent surveys, anything else

Title: {title}
Abstract: {abstract}"""

def call(client, title, abstract):
    r = client.messages.create(model=MODEL, max_tokens=400,
                               messages=[{"role": "user", "content": PROMPT.format(title=title, abstract=abstract)}])
    txt = r.content[0].text
    js = json.loads(re.findall(r"\{[^{}]*\}", txt)[-1])  # last JSON object (model sometimes reasons first)
    assert js["app"] in APPS and js["level"] in LEVELS, txt
    return js

def main(inp="real_abstracts_raw.csv", cache="annotations_raw.jsonl"):
    d = pd.read_csv(inp)
    done = {}
    if os.path.exists(cache):
        for line in open(cache):
            j = json.loads(line)
            if "app" in j: done[j["openalex_id"]] = j
    client = anthropic.Anthropic(api_key=os.environ["ANTROPHIC_API_KEY"], timeout=60, max_retries=3)
    todo = d[~d.openalex_id.isin(done)]
    with cf.ThreadPoolExecutor(6) as ex, open(cache, "a") as fh:
        futs = {ex.submit(call, client, r.title, r.abstract): r.openalex_id for r in todo.itertuples()}
        for f in cf.as_completed(futs):
            oid = futs[f]
            try:
                js = f.result(); js["openalex_id"] = oid; js["annotator"] = MODEL
            except Exception as e:
                js = {"openalex_id": oid, "error": f"{type(e).__name__}: {str(e)[:200]}"}
            fh.write(json.dumps(js) + "\n"); fh.flush(); done[oid] = js
    ok = {k: v for k, v in done.items() if "app" in v}
    print("annotated", len(ok), "of", len(d), "errors", len(d) - len(ok), flush=True)

if __name__ == "__main__":
    main()
