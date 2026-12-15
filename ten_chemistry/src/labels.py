"""Ordinal TRIZ-inspired labels (A: specific energy, B: cycle-life robustness), 1-5.
Rule: representative value = midpoint of the reported range in battery_label_evidence.csv
(lower bound + highest reported value where only lower bounds exist); bins
A: <60, 60-100, 100-140, 140-200, >200 Wh/kg;  B: <500, 500-1000, 1000-2000, 2000-3000, >=3000 cycles.
Li-polymer has no openable cycle-life source; it takes the LCO class (LCO-type cathode in pouch cells)."""
REP = {  # (specific energy Wh/kg, cycle life)
    "VRLA": (40, 750), "NiCd": (62.5, 2250), "NiMH": (75, 400), "ZEBRA": (107.5, 4500),
    "LiPo": (175, 750), "LFP": (115, 4000), "LMO": (115, 500), "LCO": (185, 750),
    "NMC": (185, 1500), "NCA": (225, 410),
}
def _bin(x, edges):
    return 1 + sum(x >= e for e in edges)
LABELS = {c: (_bin(a, [60, 100, 140, 200]), _bin(b, [500, 1000, 2000, 3000])) for c, (a, b) in REP.items()}
