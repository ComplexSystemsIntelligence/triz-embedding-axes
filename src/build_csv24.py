"""Convert data24/<gen>_<mode>.jsonl to cards24_<gen>_<mode>.csv (sorted by card_id, design columns only)
and build the name-masked variants of the two controlled corpora with mask_names.mask."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import json, pandas as pd
import design24, mask_names

COLS = ["concept", "app", "duty", "style", "focus", "card_id", "text", "attempts", "model", "leak_free"]
ids = sorted(r["card_id"] for r in design24.design_rows())
for gen in ("gemini", "claude"):
    for mode in ("controlled", "explicit"):
        L = [json.loads(l) for l in open(f"data24/{gen}_{mode}.jsonl")]
        df = pd.DataFrame(L).drop_duplicates("card_id", keep="last").sort_values("card_id").reset_index(drop=True)
        assert df.card_id.tolist() == ids, (gen, mode, len(df))
        df[COLS].to_csv(f"data24/cards24_{gen}_{mode}.csv", index=False)
        if mode == "controlled":
            m = df[COLS].copy(); m["text"] = m.text.map(mask_names.mask)
            m.to_csv(f"data24/cards24_{gen}_masked.csv", index=False)
            print(gen, "masked residual hits:", mask_names.residuals(m.text))
        print(gen, mode, len(df), "leak_free", int(df.leak_free.sum()))
