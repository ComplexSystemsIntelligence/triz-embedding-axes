"""Ordinal labels for the 24-chemistry study (A specific energy, B cycle-life robustness; 1-5).
Same rule and bins as labels.py: representative value = midpoint of the union of the reported (non-projected)
ranges in battery_label_evidence_24.csv; where only lower bounds exist, midpoint between the lower bound and the
highest reported value; projected values only where no demonstrated value exists. Bins A: <60, 60-100, 100-140,
140-200, >200 Wh/kg; B: <500, 500-1000, 1000-2000, 2000-3000, >=3000 cycles. The ten original chemistries keep
their published representative values."""
from labels import REP as REP10, _bin
REP = dict(REP10)
REP.update({
    "PbC": (35.5, 1750),      # 30-41 Wh/kg; 1500-2000 cycles
    "NiFe": (39.5, 3000),     # 19-60; 3000
    "NiZn": (90, 300),        # 80-100; cycle life only described as short (no number) -> class 1, qualitative
    "ZnAir": (380, 650),      # 300-460; 200-1100 (lab prototypes)
    "NaS": (170, 3500),       # 100-240; 2500-4500
    "NaIon": (137.5, 4500),   # 100-175; 3000-6000
    "VRFB": (30, 15000),      # 10-50 (electrolyte/stack); 10000-20000
    "ZnBr": (57.5, 1750),     # 30-85; 1500-2000
    "LTO": (65, 5000),        # 50-80; 3000-7000
    "LMFP": (210, 5000),      # 210 (secondary); no end-of-life count, projected 5000
    "NMC811": (272, 1500),    # 244-300; 1250-1750
    "SiAnode": (395, 1200),   # 288-502; lower bounds 400 and 2000
    "LiS": (500, 300),        # 400-600; 100-500 (prototypes)
    "SSB": (335, 837.5),      # 270-400; 675-1000 (company/pouch cells)
})
LABELS = {c: (_bin(a, [60, 100, 140, 200]), _bin(b, [500, 1000, 2000, 3000])) for c, (a, b) in REP.items()}
LOW_CONFIDENCE = ["NiZn", "LMFP", "ZnAir", "LiS", "SSB", "SiAnode"]
