"""Ablation corpus: same design, but the generator is asked to state the two properties qualitatively (no numbers)."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import os, re, json, concurrent.futures as cf
import generate_cards as G
from design import design_rows

G.RULES = """Rules:
- Where relevant, characterise in qualitative words the chemistry's typical energy stored per unit mass and its typical cycling endurance.
- Do NOT use any digits or numeric values (no voltages, temperatures, percentages, years, capacities).
- Describe realistic engineering practice for this combination: cell format, integration, charging regime, thermal management, monitoring, protection, maintenance, operating conditions.
- Name the chemistry explicitly (in the first sentence, or in the Chemistry field).
- Output only the card, no title line, no markdown emphasis."""
G.FORB_RE = re.compile(r"\d")
OUT = "data/cards_explicit.jsonl"
if __name__ == "__main__":
    client = G.genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    done = {json.loads(l)["card_id"] for l in open(OUT)} if os.path.exists(OUT) else set()
    rows = [r for r in design_rows() if r["card_id"] not in done]
    with open(OUT, "a") as f, cf.ThreadPoolExecutor(8) as ex:
        futs = {ex.submit(G.gen, client, r): r for r in rows}
        for fu in cf.as_completed(futs):
            try: f.write(json.dumps(fu.result()) + "\n"); f.flush()
            except Exception as e: print("ERR", futs[fu]["card_id"], repr(e)[:200])
    print("total", sum(1 for _ in open(OUT)))
