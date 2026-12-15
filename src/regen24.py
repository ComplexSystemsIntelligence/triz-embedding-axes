"""Second generation pass for the 24-chemistry corpora.
(1) The chemistry name 'NMC811' contains digits; the leakage filters are applied after removing this name.
(2) Claude specification cards that stopped at max_tokens=500 are regenerated with max_tokens=1500.
(3) Any card that still fails the (name-exempted) filter is regenerated (up to 8 attempts).
Regenerated rows are appended to data24/<gen>_<mode>.jsonl; build_csv24.py keeps the last row per card_id."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import os, re, json, certifi, concurrent.futures as cf, importlib
os.environ["SSL_CERT_FILE"] = certifi.where()
import design24
NAME_RE = re.compile(r"\b(?:NMC|NCM)[\s-]?811\b", re.I)
TRIES = 8

def filters(mode):
    import generate_cards as G
    importlib.reload(G)
    if mode == "explicit":
        import generate_cards_explicit as E; importlib.reload(E)
    G.CONCEPTS = design24.CONCEPTS
    return G

def leak_free(G, txt):
    return bool(txt) and not G.FORB_RE.search(NAME_RE.sub("", txt))

def claude_one(client, G, r, max_tokens=1500):
    last, stops, tin, tout = None, [], 0, 0
    for t in range(TRIES):
        resp = client.messages.create(model="claude-sonnet-5-5", max_tokens=max_tokens, thinking={"type": "between_tools"},
                                      messages=[{"role": "user", "content": G.prompt(r)}])
        tin += resp.usage.input_tokens; tout += resp.usage.output_tokens; stops.append(resp.stop_reason)
        txt = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip(); last = txt
        if leak_free(G, txt) and resp.stop_reason != "max_tokens":
            return dict(r, text=txt, attempts=t + 1, model="claude-sonnet-5-5", leak_free=True, tok_in=tin, tok_out=tout, stop=stops, regen=True)
    return dict(r, text=last, attempts=TRIES, model="claude-sonnet-5-5", leak_free=leak_free(G, last), tok_in=tin, tok_out=tout, stop=stops, regen=True)

def gemini_one(client, G, r):
    from google.genai import types
    last = None
    for t in range(TRIES):
        resp = client.models.generate_content(model=G.MODEL, contents=G.prompt(r), config=types.GenerateContentConfig(
            temperature=1.0, seed=2000 + t, thinking_config=types.ThinkingConfig(thinking_budget=0), http_options=types.HttpOptions(timeout=90000)))
        txt = (resp.text or "").strip(); last = txt
        if leak_free(G, txt):
            return dict(r, text=txt, attempts=t + 1, model=G.MODEL, leak_free=True, regen=True)
    return dict(r, text=last, attempts=TRIES, model=G.MODEL, leak_free=False, regen=True)

if __name__ == "__main__":
    import anthropic
    from google import genai
    ccl = anthropic.Anthropic(api_key=os.environ["ANTROPHIC_API_KEY"], max_retries=10, timeout=180)
    gcl = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    for gen in ("claude", "gemini"):
        for mode in ("controlled", "explicit"):
            G = filters(mode); path = f"data24/{gen}_{mode}.jsonl"
            rows = {}
            for l in open(path):
                x = json.loads(l); rows[x["card_id"]] = x
            todo = []
            for cid, x in rows.items():
                trunc = gen == "claude" and (x.get("stop") or [None])[-1] == "max_tokens"
                if trunc or not leak_free(G, x["text"]): todo.append(x)
            print(gen, mode, "regenerate", len(todo), flush=True)
            base = [{k: x[k] for k in ("concept", "app", "duty", "style", "focus", "card_id")} for x in todo]
            with open(path, "a") as f, cf.ThreadPoolExecutor(6) as ex:
                fn = (lambda r: claude_one(ccl, G, r)) if gen == "claude" else (lambda r: gemini_one(gcl, G, r))
                for fu in cf.as_completed([ex.submit(fn, r) for r in base]):
                    try: f.write(json.dumps(fu.result()) + "\n"); f.flush()
                    except Exception as e: print("ERR", repr(e)[:200], flush=True)
            # re-flag every row with the name-exempted filter (stored as the last line per card)
            rows = {}
            for l in open(path):
                x = json.loads(l); rows[x["card_id"]] = x
            with open(path, "w") as f:
                for cid in sorted(rows):
                    x = rows[cid]; x["leak_free"] = leak_free(G, x["text"]); f.write(json.dumps(x) + "\n")
            print(gen, mode, "not leak-free after pass:", sum(not x["leak_free"] for x in rows.values()),
                  "truncated:", sum((x.get("stop") or [None])[-1] == "max_tokens" for x in rows.values()), flush=True)
