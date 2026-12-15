"""Remove every sentence, clause or specification field that mentions ageing, care or cycling-endurance behaviour
(deep/over-discharge, capacity fade, memory effect, degradation, sulfation, swelling, replacement, conditioning,
equalisation, tolerance of cycling, storage-at-charge advice, cut-offs) from the controlled cards -> cards24_<gen>_stripped.csv."""
import re, pandas as pd
PAT = re.compile(r"deep(ly)?[- ]?(discharg|depletion|cycl)|over-?discharg|discharge depth|depth of discharge|capacity (fade|loss|depression)|fade|"
                 r"memory|voltage depression|degrad|sul(f|ph)at|swell|wear|ageing|aging|\bage[sd]?\b|stress|replac|retire|condition(ing)? (cycle|charge|discharge)|"
                 r"equali[sz]|toleran|tolerat|withstand|robust|reversib|state[- ]of[- ](charge|discharge|health)|full(y)? charge|fully empty|"
                 r"top[- ]?(up|off)|stor(age|e)\b|cut-?off|lockout|preserve|longev|lasting|long-lived|reliab", re.I)
SPLIT = re.compile(r"(?<=[.;!?])\s+|\n+")
for gen in ["gemini", "claude"]:
    df = pd.read_csv(f"data24/cards24_{gen}_controlled.csv"); out, frac = [], []
    for t in df.text:
        parts = [p for p in SPLIT.split(t) if p.strip()]; keep = [p for p in parts if not PAT.search(p)]
        if not keep: keep = parts[:1]
        s = " ".join(keep); out.append(s); frac.append(1 - len(s) / len(t))
    df = df.assign(text=out, removed_share=frac); df.to_csv(f"data24/cards24_{gen}_stripped.csv", index=False)
    print(gen, f"mean removed share {sum(frac)/len(frac):.2f}", "cards touched", sum(f > 0 for f in frac), "residual", sum(bool(PAT.search(s)) for s in out))
