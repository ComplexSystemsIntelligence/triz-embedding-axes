"""Name-masked copy of a card corpus: chemistry names, constituent-element names and abbreviations
replaced by a neutral token ('battery'). Extended to the 24-chemistry design (design24.py).

Usage: python mask_names.py <in.csv> <out.csv>   (default data/cards.csv -> data/cards_masked.csv)
Compound names come first in the alternation so that e.g. 'zinc-air' is masked as one unit.
Element symbols / two-letter abbreviations are matched case-sensitively ((?-i:...)).
"""
import re, sys, pandas as pd

# ---- original ten chemistries (unchanged) ----
TERMS = [r"valve[- ]regulated", r"lead[- ]acid", r"\bVRLA\b", r"nickel[- ]cadmium", r"\bNi-?Cd\b", r"nickel[- ]metal[- ]hydride",
         r"\bNi-?MH\b", r"metal[- ]hydride", r"\bZEBRA\b", r"sodium[- ]nickel[- ]chloride", r"NaNiCl\S*",
         r"lithium[- ]iron[- ]phosphate", r"\bLiFePO\S*", r"\bLFP\b", r"lithium[- ]manganese[- ]oxide", r"\bLMO\b",
         r"lithium[- ]cobalt[- ]oxide", r"\bLCO\b", r"lithium[- ]nickel[- ]manganese[- ]cobalt( oxide)?", r"\bNMC\b",
         r"lithium[- ]nickel[- ]cobalt[- ]alumin(i)?um( oxide)?", r"\bNCA\b", r"lithium[- ]polymer", r"\bLi-?(ion|polymer|Po)\b"]
# ---- fourteen added chemistries: compound names and abbreviations ----
TERMS += [r"lead[- ]carbon", r"carbon[- ]enhanced", r"\bPb-?C\b", r"\bPbA\b",
          r"nickel[- ]iron", r"\bNi-?Fe\b", r"nickel[- ]zinc", r"\bNi-?Zn\b",
          r"zinc[- ]air", r"\bZn-?air\b", r"\bZAB\b",
          r"sodium[- ]sulph?fur", r"sodium[- ]sulfur", r"\bNa-?S\b", r"\bNAS\b",
          r"sodium[- ]ions?", r"\bNa-?ion\b", r"\bSIBs?\b",
          r"vanadium[- ]redox([- ]flow)?", r"\bV-?RFBs?\b", r"\bVRBs?\b", r"\bredox\b",
          r"zinc[- ]bromine", r"\bZn-?Br\S*", r"\bZBFBs?\b", r"\bZBBs?\b",
          r"lithium[- ]titanate", r"\btitanate\b", r"\bLTO\b", r"\bLi4Ti5O12\b",
          r"lithium[- ]manganese[- ]iron[- ]phosphate", r"\bLMFP\b", r"\bLiMn\S*",
          r"\bNMC-?811\b", r"\bNCM\S*", r"high[- ]nickel", r"nickel[- ]rich", r"\bNi-?rich\b",
          r"silicon[- ](carbon|graphite|dominant|anode)", r"\bSi-?(anode|C|graphite|dominant)\b", r"\bSiO\S*",
          r"lithium[- ]sulph?fur", r"\bLi-?S\b", r"\bpoly-?sul(f|ph)ides?\b",
          r"solid[- ]state", r"lithium[- ]metal", r"\bLi-?metal\b", r"\bSSBs?\b", r"\bASSBs?\b"]
# ---- generic tokens and constituent-element names (case-insensitive) ----
TERMS += [r"lithium[- ]ions?", r"\bion\b", r"\blithium\b", r"\bcadmium\b", r"\bnickel\b", r"\bcobalt\b", r"\bmanganese\b",
          r"\balumin(i)?um\b", r"\bsodium\b", r"\bchloride\b", r"\bphosphate\b", r"\bhydride\b", r"\bpolymer\b", r"\blead\b",
          r"\biron\b", r"\boxide\b",
          r"\bcarbon\b", r"\bzinc\b", r"\bzincate\b", r"\w*sul(f|ph)\w*", r"\bvanadium\b", r"\bvanadyl\b", r"\bbromine\b",
          r"\bbromide\b", r"\bbromo\w*", r"(beta|β)[- ]?alumina", r"\balumina\b", r"\btitanium\b", r"\bsilicon\b", r"\bpotassium\b", r"\bphosphorus\b"]
# ---- element symbols, case-sensitive ----
TERMS += [r"(?-i:\b(Li|Na|Ni|Cd|Co|Mn|Al|Fe|Zn|Pb|Ti|Si|Br|Cl|KOH|NaOH|LiOH|PbO2|PbSO4|NiOOH|MH)\b)"]
RX = re.compile("|".join(TERMS), re.I)

# residual check: anything identifying a chemistry that survives masking
CHECK = re.compile("|".join([
    r"\blead\b|\b(nickel|cadmium|hydride|zebra|lithium|sodium|chloride|phosphate|cobalt|manganese|alumin|zinc|bromin|"
    r"bromide|vanad|titan|silicon|potassium|redox|solid[- ]state|oxide)|sul(f|ph)|\biron\b|\bions?\b|\bpolymer\b|\bcarbon\b",
    r"(?-i:\b(VRLA|PbC|NiCd|NiMH|NiFe|NiZn|NaS|LFP|LMFP|LMO|LCO|NMC|NCA|LTO|LiS|SSB|VRFB|ZnBr|LiPo|Li|Na|Ni|Cd|Co|Mn|Al|Fe|Zn|Pb|Ti|Si|Br|Cl|V|S)\b)"]), re.I)


def mask(t):
    t = RX.sub("X", t)
    t = re.sub(r"X([\s\-/,()]*X)+", "X", t)
    return t.replace("X", "battery")


def residuals(texts):
    hits = {}
    for t in texts:
        for m in CHECK.finditer(t):
            if m.group(0) == "V" and t[max(0, m.start() - 6):m.start()].lower() == "delta-":
                continue  # 'negative delta-V' charge termination, not a vanadium symbol
            k = m.group(0).lower(); hits[k] = hits.get(k, 0) + 1
    return dict(sorted(hits.items(), key=lambda kv: -kv[1]))


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "data/cards.csv"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data/cards_masked.csv"
    df = pd.read_csv(src); df["text"] = df.text.map(mask); df.to_csv(dst, index=False)
    print(dst, len(df), "residual hits:", residuals(df.text))
