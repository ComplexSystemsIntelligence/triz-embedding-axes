"""Generate the 24-chemistry technology-card corpora with Gemini or Claude.

Usage: python gen24.py {gemini|claude} {controlled|explicit} [seed_jsonl]

The prompt text, RULES and leakage filter are taken unchanged from generate_cards.py (controlled)
and generate_cards_explicit.py (explicit: its RULES and digits-only filter); only the concept
dictionary is swapped for design24.CONCEPTS (identical display names for the original ten).
Output is appended incrementally to data24/<gen>_<mode>.jsonl and resumes on restart.
"""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import os, sys, json, time, shutil, certifi, concurrent.futures as cf
os.environ["SSL_CERT_FILE"] = certifi.where()

GEN, MODE = sys.argv[1], sys.argv[2]
SEED = sys.argv[3] if len(sys.argv) > 3 else None
import generate_cards as G
if MODE == "explicit":
    import generate_cards_explicit  # noqa: F401  (sets G.RULES and G.FORB_RE = digits only)
import design24
G.CONCEPTS = design24.CONCEPTS          # prompt() reads the module-level CONCEPTS
TRIES = 8
OUT = f"data24/{GEN}_{MODE}.jsonl"
os.makedirs("data24", exist_ok=True)


def gen_gemini(client, r):
    from google.genai import types
    last, tin, tout = None, 0, 0
    for t in range(TRIES):
        resp = client.models.generate_content(
            model=G.MODEL, contents=G.prompt(r),
            config=types.GenerateContentConfig(temperature=1.0, seed=1000 + t,
                thinking_config=types.ThinkingConfig(thinking_budget=0),
                http_options=types.HttpOptions(timeout=90000)))
        um = resp.usage_metadata
        tin += (um.prompt_token_count or 0) if um else 0
        tout += (um.candidates_token_count or 0) if um else 0
        txt = (resp.text or "").strip()
        last = txt
        if txt and not G.FORB_RE.search(txt):
            return dict(r, text=txt, attempts=t + 1, model=G.MODEL, leak_free=True, tok_in=tin, tok_out=tout)
    return dict(r, text=last, attempts=TRIES, model=G.MODEL, leak_free=False, tok_in=tin, tok_out=tout)


CLAUDE = "claude-sonnet-5-5"

def gen_claude(client, r):
    # temperature is not accepted by this model (HTTP 400), so default sampling is used;
    # thinking is switched off ('between_tools' is the API's no-thinking mode), matching thinking_budget=0 for Gemini
    last, tin, tout, stops = None, 0, 0, []
    for t in range(TRIES):
        resp = client.messages.create(model=CLAUDE, max_tokens=500, thinking={"type": "between_tools"},
                                      messages=[{"role": "user", "content": G.prompt(r)}])
        tin += resp.usage.input_tokens; tout += resp.usage.output_tokens
        stops.append(resp.stop_reason)
        txt = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()
        last = txt
        if txt and not G.FORB_RE.search(txt):
            return dict(r, text=txt, attempts=t + 1, model=CLAUDE, leak_free=True, tok_in=tin, tok_out=tout,
                        stop=stops)
    return dict(r, text=last, attempts=TRIES, model=CLAUDE, leak_free=False, tok_in=tin, tok_out=tout, stop=stops)


if __name__ == "__main__":
    if SEED and not os.path.exists(OUT):
        shutil.copy(SEED, OUT)
    if GEN == "gemini":
        from google import genai
        client = genai.Client(api_key=os.environ["GEMINI_API_KEY"]); fn, nw = gen_gemini, 8
    else:
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["ANTROPHIC_API_KEY"], max_retries=10, timeout=120)
        fn, nw = gen_claude, 6
    for rnd in range(4):  # rerun rows lost to API errors
        done = {json.loads(l)["card_id"] for l in open(OUT)} if os.path.exists(OUT) else set()
        rows = [r for r in design24.design_rows() if r["card_id"] not in done]
        print(GEN, MODE, "round", rnd, "todo", len(rows), flush=True)
        if not rows: break
        with open(OUT, "a") as f, cf.ThreadPoolExecutor(nw) as ex:
            futs = {ex.submit(fn, client, r): r for r in rows}
            for i, fu in enumerate(cf.as_completed(futs)):
                try:
                    f.write(json.dumps(fu.result()) + "\n"); f.flush()
                except Exception as e:
                    print("ERR", futs[fu]["card_id"], repr(e)[:200], flush=True)
                if i % 100 == 0: print(i, flush=True)
        time.sleep(5)
    print("total", sum(1 for _ in open(OUT)))
