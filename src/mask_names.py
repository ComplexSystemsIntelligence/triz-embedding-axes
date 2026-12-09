"""Name-masked copy of the corpus: chemistry names, element names and abbreviations replaced by neutral tokens."""
import re, pandas as pd
TERMS = [r"valve[- ]regulated", r"lead[- ]acid", r"\bVRLA\b", r"nickel[- ]cadmium", r"\bNi-?Cd\b", r"nickel[- ]metal[- ]hydride",
         r"\bNi-?MH\b", r"metal[- ]hydride", r"\bZEBRA\b", r"sodium[- ]nickel[- ]chloride", r"NaNiCl\S*",
         r"lithium[- ]iron[- ]phosphate", r"\bLiFePO\S*", r"\bLFP\b", r"lithium[- ]manganese[- ]oxide", r"\bLMO\b",
         r"lithium[- ]cobalt[- ]oxide", r"\bLCO\b", r"lithium[- ]nickel[- ]manganese[- ]cobalt( oxide)?", r"\bNMC\b",
         r"lithium[- ]nickel[- ]cobalt[- ]alumin(i)?um( oxide)?", r"\bNCA\b", r"lithium[- ]polymer", r"\bLi-?(ion|polymer|Po)\b",
         r"lithium[- ]ions?", r"\bion\b", r"\blithium\b", r"\bcadmium\b", r"\bnickel\b", r"\bcobalt\b", r"\bmanganese\b", r"\balumin(i)?um\b", r"\bsodium\b",
         r"\bchloride\b", r"\bphosphate\b", r"\bhydride\b", r"\bpolymer\b", r"\blead\b", r"\biron\b", r"\boxide\b"]
RX = re.compile("|".join(TERMS), re.I)
def mask(t):
    t = RX.sub("X", t)
    t = re.sub(r"X([\s\-/,()]*X)+", "X", t)
    return t.replace("X", "battery")
if __name__ == "__main__":
    df = pd.read_csv("data/cards.csv"); df["text"] = df.text.map(mask); df.to_csv("data/cards_masked.csv", index=False)
    print(df.text.iloc[0][:400]); print(df.text.iloc[150][:400])
