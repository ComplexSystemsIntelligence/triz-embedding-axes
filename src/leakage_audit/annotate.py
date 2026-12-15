"""LLM annotation of the semantic leakage audit sample (sample480.csv) with the fixed rubric (audit_rubric.md).
Annotators: claude-sonnet-5-5 (anthropic SDK, default sampling, thinking off) and gemini-2.5-flash (google-genai SDK,
temperature 0, thinking budget 0). Cards are sent in batches of BATCH under neutral ids (generator hidden);
results are cached per annotator in ann_<name>.jsonl so the run can resume.
Usage: python annotate.py claude|gemini [limit]"""
import os, sys, json, re, time
import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
import pandas as pd

BATCH = 5
FIELDS = ["A_cue", "A_polarity", "B_cue", "B_polarity", "identity_cue", "app_cue"]
ALLOWED = {"A_cue": {"none", "indirect", "direct"}, "B_cue": {"none", "indirect", "direct"},
           "A_polarity": {"high", "low", "mixed", "na"}, "B_polarity": {"high", "low", "mixed", "na"},
           "identity_cue": {"yes", "no"}, "app_cue": {"yes", "no"}}
RUBRIC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "audit_rubric.md")).read()
SYSTEM = ("You are a careful annotator for a text-leakage audit of short technical descriptions of battery packs. "
          "Apply the following rubric exactly.\n\n" + RUBRIC +
          "\n\nReturn ONLY a JSON array with one object per card, in the order given, using the card ids provided. "
          "No prose, no markdown fences.")

def user_msg(batch):
    parts = [f"Annotate these {len(batch)} cards.\n"]
    for cid, text in batch:
        parts.append(f"=== card_id: {cid} ===\n{text}\n")
    return "\n".join(parts)

def parse(raw, ids):
    m = re.search(r"\[.*\]", raw, re.S)
    arr = json.loads(m.group(0))
    out = {}
    for o in arr:
        cid = str(o.get("card_id"))
        if cid not in ids:
            continue
        rec = {f: str(o.get(f, "")).strip().lower() for f in FIELDS}
        for f in FIELDS:
            if rec[f] not in ALLOWED[f]:
                raise ValueError(f"bad value {f}={rec[f]}")
        rec["A_evidence"] = str(o.get("A_evidence", "") or "")
        rec["B_evidence"] = str(o.get("B_evidence", "") or "")
        out[cid] = rec
    if set(out) != set(ids):
        raise ValueError("missing ids")
    return out

def call_claude(client, msg):
    r = client.messages.create(model="claude-sonnet-5-5", max_tokens=3000, system=SYSTEM,
                               thinking={"type": "between_tools"},
                               messages=[{"role": "user", "content": msg}])
    txt = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    return txt, r.usage.input_tokens, r.usage.output_tokens

def call_gemini(client, msg):
    from google.genai import types
    r = client.models.generate_content(
        model="gemini-2.5-flash", contents=msg,
        config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0,
                                           response_mime_type="application/json",
                                           thinking_config=types.ThinkingConfig(thinking_budget=0)))
    u = r.usage_metadata
    return r.text, u.prompt_token_count or 0, u.candidates_token_count or 0

def main(name, limit=None):
    S = pd.read_csv("sample480.csv")
    S["nid"] = [f"c{i:03d}" for i in range(len(S))]
    S = S.sample(frac=1, random_state=7).reset_index(drop=True)   # interleave generators/chemistries in batches
    out_f = f"ann_{name}.jsonl"
    done = set()
    if os.path.exists(out_f):
        done = {json.loads(l)["nid"] for l in open(out_f)}
    todo = S[~S.nid.isin(done)]
    if limit:
        todo = todo.head(int(limit))
    if name == "claude":
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["ANTROPHIC_API_KEY"], timeout=180, max_retries=2); fn = call_claude
    else:
        from google import genai
        client = genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options=__import__("google.genai.types", fromlist=["x"]).HttpOptions(timeout=180000)); fn = call_gemini
    tin = tout = 0
    rows = list(todo.itertuples())
    for i in range(0, len(rows), BATCH):
        b = rows[i:i + BATCH]
        ids = [r.nid for r in b]
        t0 = time.time()
        for attempt in range(3):
            try:
                txt, a, o = fn(client, user_msg([(r.nid, r.text) for r in b]))
                tin += a; tout += o
                res = parse(txt, set(ids))
                print(f"batch {i // BATCH} ok: in {a} out {o} ({time.time() - t0:.0f}s)", flush=True)
                break
            except Exception as e:
                print("retry", ids[0], type(e).__name__, str(e)[:120], flush=True); time.sleep(3)
        else:
            print("FAILED batch", ids, flush=True); continue
        with open(out_f, "a") as f:
            for r in b:
                f.write(json.dumps({"nid": r.nid, "uid": r.uid, "annotator": name, **res[r.nid]}) + "\n")
    print(f"{name}: tokens in {tin} out {tout}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
