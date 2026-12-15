"""Embed the six 24-chemistry card corpora, the pole sentences and 24 name-only sentences.

Usage: python embed24.py <encoder> [<encoder> ...]   encoders: gemini001 gemini2 mpnet qwen3_06b qwen3_8b
Reads data24/cards24_<corpus>.csv (sorted by card_id); writes data24/emb24_<encoder>.npz with keys
= corpus names + A_high/A_low/B_high/B_low + names (float32, rows aligned with the CSVs / anchors.py
order / concept keys sorted alphabetically). Per-key caches in data24/cache/ allow resuming.
"""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import os, sys, time, certifi, numpy as np, pandas as pd, concurrent.futures as cf
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ.setdefault("HF_HOME", os.path.abspath(".hf")); os.environ["HF_HUB_DISABLE_XET"] = "1"
from anchors import ANCHORS
import design24

CORPORA = ["gemini_controlled", "gemini_explicit", "claude_controlled", "claude_explicit", "gemini_masked", "claude_masked"]
ENCODER_IDS = {"gemini001": "gemini-embedding-001 (output_dimensionality=768)", "gemini2": "gemini-embedding-2",
               "mpnet": "sentence-transformers/all-mpnet-base-v2", "qwen3_8b": "alibaba/qwen3-embedding-8b (Vercel AI gateway)",
               "qwen3_06b": "Qwen/Qwen3-Embedding-0.6B (local, sentence-transformers)"}


def retry(fn, *a, n=8):
    for k in range(n):
        try:
            return fn(*a)
        except Exception as e:
            code = getattr(e, "status_code", None) or getattr(e, "code", None)
            if k == n - 1 or (isinstance(code, int) and 400 <= code < 500 and code != 429): raise
            time.sleep(min(60, 2 ** k)); print("retry", k, repr(e)[:150], flush=True)


def gemini001(texts):
    from google import genai; from google.genai import types
    cl = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    out = []
    for i in range(0, len(texts), 100):
        r = retry(lambda b: cl.models.embed_content(model="gemini-embedding-001", contents=b,
                  config=types.EmbedContentConfig(output_dimensionality=768)), texts[i:i + 100])
        out += [e.values for e in r.embeddings]
    return np.array(out)


def gemini2(texts):
    from google import genai
    cl = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    def one(t):  # one text per request: a list would be merged into one embedding
        r = retry(lambda x: cl.models.embed_content(model="gemini-embedding-2", contents=x), t)
        assert len(r.embeddings) == 1
        return r.embeddings[0].values
    with cf.ThreadPoolExecutor(8) as ex:
        return np.array(list(ex.map(one, texts)))


_MP = None
def mpnet(texts):
    global _MP
    from sentence_transformers import SentenceTransformer
    _MP = _MP or SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
    return _MP.encode(texts, batch_size=32, show_progress_bar=False)


def qwen3_8b(texts):
    from openai import OpenAI
    cl = OpenAI(api_key=os.environ["AI_GATEWAY_API_KEY"], base_url="https://ai-gateway.vercel.sh/v1")
    out = []
    for i in range(0, len(texts), 32):
        r = retry(lambda b: cl.embeddings.create(model="alibaba/qwen3-embedding-8b", input=b), texts[i:i + 32])
        d = sorted(r.data, key=lambda e: e.index); assert len(d) == len(texts[i:i + 32])
        out += [e.embedding for e in d]
    return np.array(out)


_QW = None
def qwen3_06b(texts):
    """Open-weights Qwen3-Embedding-0.6B run locally (CPU); documents encoded without an instruction prompt."""
    global _QW
    from sentence_transformers import SentenceTransformer
    _QW = _QW or SentenceTransformer("Qwen/Qwen3-Embedding-0.6B", device="cpu", model_kwargs={"dtype": "float32"})
    return _QW.encode(texts, batch_size=16, show_progress_bar=False)


def texts_by_key():
    T = {}
    for c in CORPORA:
        df = pd.read_csv(f"data24/cards24_{c}.csv")
        assert df.card_id.is_monotonic_increasing and len(df) == 684
        T[c] = df.text.tolist()
    for ax in "AB":
        for pole in ("high", "low"):
            T[f"{ax}_{pole}"] = list(ANCHORS[ax][pole])
    T["names"] = [f"A {design24.CONCEPTS[k][0]} battery." for k in sorted(design24.CONCEPTS)]
    return T


if __name__ == "__main__":
    T = texts_by_key(); os.makedirs("data24/cache", exist_ok=True)
    for name in sys.argv[1:]:
        fn = {"gemini001": gemini001, "gemini2": gemini2, "mpnet": mpnet, "qwen3_8b": qwen3_8b, "qwen3_06b": qwen3_06b}[name]
        out = {}
        for k, tx in T.items():
            cp = f"data24/cache/{name}__{k}.npy"
            if os.path.exists(cp):
                X = np.load(cp)
            else:
                X = np.asarray(fn(tx), dtype=np.float32); np.save(cp, X)
            assert X.shape[0] == len(tx) and np.isfinite(X).all()
            out[k] = X.astype(np.float32); print(name, k, X.shape, flush=True)
        np.savez(f"data24/emb24_{name}.npz", **out)
