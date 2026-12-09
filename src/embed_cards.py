"""Embed the cards with three encoders; caches to data/emb_<model>.npy aligned with data/cards.csv order."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))

import os, sys, json, certifi, numpy as np, pandas as pd, concurrent.futures as cf
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ.setdefault("HF_HOME", os.path.abspath(".hf")); os.environ["HF_HUB_DISABLE_XET"] = "1"

def load_cards():
    L = [json.loads(l) for l in open("data/cards.jsonl")]
    df = pd.DataFrame(L).sort_values("card_id").reset_index(drop=True)
    df.to_csv("data/cards.csv", index=False)
    return df

def gemini001(texts):
    from google import genai; from google.genai import types
    cl = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    out = []
    for i in range(0, len(texts), 100):
        r = cl.models.embed_content(model="gemini-embedding-001", contents=texts[i:i+100],
                                    config=types.EmbedContentConfig(output_dimensionality=768))
        out += [e.values for e in r.embeddings]
    return np.array(out)

def gemini2(texts):
    from google import genai; from google.genai import types
    cl = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    def one(t):  # one text per request: a list would be merged into one embedding
        r = cl.models.embed_content(model="gemini-embedding-2", contents=t)
        return r.embeddings[0].values
    with cf.ThreadPoolExecutor(8) as ex:
        return np.array(list(ex.map(one, texts)))

def mpnet(texts):
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
    return m.encode(texts, batch_size=32, show_progress_bar=False)

if __name__ == "__main__":
    df = load_cards(); texts = df.text.tolist()
    for name in sys.argv[1:]:
        X = {"gemini001": gemini001, "gemini2": gemini2, "mpnet": mpnet}[name](texts)
        np.save(f"data/emb_{name}.npy", X); print(name, X.shape)
