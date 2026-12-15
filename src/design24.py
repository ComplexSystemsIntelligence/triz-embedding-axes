"""Extended design: 24 battery chemistries, families and feasible applications (superset of design.py)."""
import itertools
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from design import APPS, DUTY, STYLE, FOCUS, CONCEPTS as C10, FEASIBLE as F10

CONCEPTS = dict(C10)
CONCEPTS.update({
    "PbC":     ("lead-carbon (carbon-enhanced lead-acid)", "lead"),
    "NiFe":    ("nickel-iron (NiFe)", "aqueous"),
    "NiZn":    ("nickel-zinc (NiZn)", "aqueous"),
    "ZnAir":   ("rechargeable zinc-air", "aqueous"),
    "NaS":     ("sodium-sulfur (NaS)", "sodium"),
    "NaIon":   ("sodium-ion (Na-ion)", "sodium"),
    "VRFB":    ("vanadium redox flow", "flow"),
    "ZnBr":    ("zinc-bromine flow", "flow"),
    "LTO":     ("lithium titanate (LTO) anode lithium-ion", "lithium"),
    "LMFP":    ("lithium manganese iron phosphate (LMFP) lithium-ion", "lithium"),
    "NMC811":  ("high-nickel NMC (NMC811) lithium-ion", "lithium"),
    "SiAnode": ("silicon-anode lithium-ion", "lithium"),
    "LiS":     ("lithium-sulfur (Li-S)", "lithium-metal"),
    "SSB":     ("solid-state lithium-metal", "lithium-metal"),
})
# family used for restricted permutations (finer than the 10-concept version)
FAMILY = {"VRLA": "lead", "PbC": "lead",
          "NiCd": "aqueous", "NiMH": "aqueous", "NiFe": "aqueous", "NiZn": "aqueous", "ZnAir": "aqueous",
          "ZEBRA": "sodium", "NaS": "sodium", "NaIon": "sodium",
          "VRFB": "flow", "ZnBr": "flow",
          "LiPo": "lithium", "LFP": "lithium", "LMFP": "lithium", "LMO": "lithium", "LCO": "lithium", "NMC": "lithium",
          "NMC811": "lithium", "NCA": "lithium", "LTO": "lithium", "SiAnode": "lithium",
          "LiS": "lithium-metal", "SSB": "lithium-metal"}

FEASIBLE = dict(F10)
FEASIBLE.update({
    "PbC": ["GRID", "UPS", "EV"], "NiFe": ["GRID", "UPS"], "NiZn": ["TOOLS", "UPS", "CE"], "ZnAir": ["GRID", "UPS"],
    "NaS": ["GRID", "UPS"], "NaIon": ["EV", "GRID"], "VRFB": ["GRID", "UPS"], "ZnBr": ["GRID", "UPS"],
    "LTO": ["EV", "GRID", "UPS"], "LMFP": ["EV", "GRID"], "NMC811": ["EV", "TOOLS"], "SiAnode": ["CE", "EV"],
    "LiS": ["EV", "CE"], "SSB": ["EV", "CE"],
})

def design_rows(concepts=None):
    rows = []
    for c, apps in FEASIBLE.items():
        if concepts is not None and c not in concepts: continue
        for a, d, s, f in itertools.product(apps, DUTY, STYLE, FOCUS):
            rows.append(dict(concept=c, app=a, duty=d, style=s, focus=f, card_id=f"{c}_{a}_{d}_{s}_{f}"))
    return rows

if __name__ == "__main__":
    print(len(CONCEPTS), len(design_rows()), len(design_rows([c for c in CONCEPTS if c not in C10])))
