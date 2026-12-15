"""Name / formula / abbreviation patterns for the 24 battery chemistries (adapted for journal abstracts).

Changes vs. the patent version: Unicode dash/space/subscript normalisation in classify(); unambiguous
chemistry acronyms (NMC/NCM, NCA, LFP, LMFP, LMO, LCO, LTO, VRLA, VRFB, (A)SSB) matched case-insensitively (title-case 'Nmc'); NMC acronym restricted to NMC|NCM (was N[CM][MC], which also hit NCC/NMM);
NaS spelled-out name restricted to sodium-sulfur/sulphur (was sodium-sulf*, which hit sodium sulfate/sulfide).

Each chemistry has a list of (regex, flags) entries; a text "names" a chemistry if any entry matches.
Abbreviations are matched case-sensitively, spelled-out names case-insensitively.
Generic 'lithium-ion' never counts as naming a Li-ion subtype.
"""
import re

I = re.I
H = r"[-\s/]?"          # hyphen / space / slash / nothing between name parts
HS = r"[-\s/]"          # hyphen / space / slash required
BAT = r"(?:batter(?:y|ies)|cells?|accumulators?|storage|secondary|rechargeable|systems?|electrodes?)"

PAT = {
    "VRLA": [(r"valve" + HS + r"regulated", I), (r"\bVRLA\b", I),
             (r"sealed" + HS + r"lead" + HS + r"acid", I), (r"absorb(?:ed|ent|tive) glass" + HS + r"mat", I), (r"\bAGM\b", 0)],
    "PbC": [(r"lead" + HS + r"carbon", I), (r"carbon" + HS + r"lead\b", I), (r"ultra" + H + r"batter", I),
            (r"carbon" + HS + r"enhanced lead", I), (r"\bPbC\b", 0)],
    "NiCd": [(r"nickel" + HS + r"cadmium", I), (r"cadmium" + HS + r"nickel", I), (r"\bNi" + H + r"Cd\b", 0)],
    "NiMH": [(r"nickel" + HS + r"metal" + HS + r"hydride", I), (r"\bNi" + H + r"MH\b", 0),
             (r"nickel" + HS + r"hydrogen\s+(?:storage|secondary|rechargeable)", I),
             (r"metal" + HS + r"hydride\s+(?:storage\s+|secondary\s+|rechargeable\s+|alkaline\s+)*batter", I)],
    "NiFe": [(r"(?:nickel" + HS + r"iron|iron" + HS + r"nickel)\s+(?:alkaline\s+|rechargeable\s+|secondary\s+|storage\s+)*(?:batter|cells?\b|accumulator)", I),
             (r"\b(?:Ni" + HS + r"Fe|NiFe|Fe" + HS + r"Ni)\s+(?:alkaline\s+|rechargeable\s+|secondary\s+)*(?:batter|cells?\b|accumulator)", 0),
             (r"edison\s+(?:batter|cell)", I)],
    "NiZn": [(r"nickel" + HS + r"zinc", I), (r"zinc" + HS + r"nickel", I), (r"\bNi" + H + r"Zn\b", 0), (r"\bZn" + H + r"Ni\b", 0)],
    "ZnAir": [(r"zinc" + HS + r"(?:air|oxygen)", I), (r"\bZn" + HS + r"(?:air|O2)\b", I)],
    "ZEBRA": [(r"\bZEBRA\b", 0), (r"sodium" + HS + r"nickel" + HS + r"chloride", I), (r"\bNa" + H + r"NiCl", 0),
              (r"sodium" + HS + r"metal" + HS + r"(?:halide|chloride)", I), (r"sodium" + HS + r"nickel\s+(?:halide\s+)?batter", I)],
    "NaS": [(r"sodium" + HS + r"sul(?:f|ph)ur", I), (r"\bNa" + H + r"S\b(?!\w)", 0), (r"\bNAS\b", 0)],
    "NaIon": [(r"sodium" + HS + r"ion\b", I), (r"\bNa" + HS + r"ion\b", I), (r"\bNa\+\s*ion", I), (r"\bSIBs?\b", 0)],
    "VRFB": [(r"vanadium" + HS + r"(?:redox|flow)", I), (r"all" + HS + r"vanadium", I),
             (r"\bVRB\b", 0), (r"\bVRFB\b", I), (r"vanadium\s+(?:electrolyte|batter|ion\s+(?:redox|flow))", I)],
    "ZnBr": [(r"zinc" + HS + r"brom", I), (r"\bZn" + H + r"Br", 0)],
    "LiPo": [(r"lithium" + HS + r"(?:ion\s+)?polymer\s+(?:secondary\s+|rechargeable\s+)*(?:batter|cells?\b)", I),
             (r"\bLi" + HS + r"(?:ion\s+)?polymer\b", I), (r"\bLiPo\b", 0), (r"\bLIPB\b", 0),
             (r"polymer\s+lithium(?:" + HS + r"ion)?\s+(?:secondary\s+|rechargeable\s+)*(?:batter|cells?\b)", I)],
    "LFP": [(r"lithium" + HS + r"iron" + HS + r"phosphate", I), (r"iron" + HS + r"lithium" + HS + r"phosphate", I),
            (r"phosphate" + HS + r"iron" + HS + r"lithium", I), (r"LiFePO", 0), (r"\bLFP\b", I)],
    "LMFP": [(r"manganese" + HS + r"iron" + HS + r"phosphate", I), (r"iron" + HS + r"manganese" + HS + r"phosphate", I),
             (r"LiMn[\dxyz./\-()]*Fe[\dxyz./\-()]*PO", 0), (r"LiFe[\dxyz./\-()]*Mn[\dxyz./\-()]*PO", 0), (r"\bLMFP\b", I), (r"\bLFMP\b", I)],
    "LMO": [(r"lithium" + HS + r"manganese" + HS + r"oxide", I), (r"lithium" + HS + r"manganate", I), (r"LiMn2O4", 0),
            (r"manganese" + HS + r"spinel", I), (r"spinel" + HS + r"(?:lithium" + HS + r")?manganese", I), (r"\bLMO\b", I)],
    "LCO": [(r"lithium" + HS + r"cobalt" + HS + r"oxide", I), (r"lithium" + HS + r"cobaltate", I), (r"LiCoO2", 0), (r"\bLCO\b", I)],
    "NMC": [(r"nickel" + HS + r"(?:manganese" + HS + r"cobalt|cobalt" + HS + r"manganese)", I),
            (r"\b(?:NMC|NCM)(?:\d{3})?\b", I), (r"LiNi[\dxyz./\-()]*(?:Co[\dxyz./\-()]*Mn|Mn[\dxyz./\-()]*Co)", 0)],
    # NMC811: NMC/NCM named together with a high-nickel marker (see classify())
    "NCA": [(r"nickel" + HS + r"cobalt" + HS + r"alumin", I), (r"\bNCA\b", I), (r"LiNi[\dxyz./\-()]*Co[\dxyz./\-()]*Al", 0)],
    "LTO": [(r"lithium" + HS + r"titanate", I), (r"lithium" + HS + r"titanium" + HS + r"oxide", I), (r"Li4Ti5O12", 0), (r"\bLTO\b", I)],
    "SiAnode": [(r"(?:silicon|\bSiO[x\d]?\b|\bSi\b|\bSi" + HS + r"(?:based|C)\b|Si/C)[^.;]{0,80}(?:anode|negative)", I),
                (r"(?:anode|negative)[^.;]{0,60}(?:silicon|\bSiO[x\d]?\b|\bSi\b)", I)],
    "LiS": [(r"lithium" + HS + r"sul(?:f|ph)ur", I), (r"\bLi" + HS + r"S\b(?!\w)", 0), (r"lithium" + HS + r"polysul", I)],
    "SSB": [(r"all" + HS + r"solid" + H + r"state", I), (r"solid" + HS + r"state\s+(?:lithium\s+|secondary\s+|rechargeable\s+)*(?:batter|cells?\b)", I),
            (r"solid" + HS + r"state\s+lithium", I), (r"\bASSBs?\b", I), (r"\bSSBs?\b", I)],
}
HIGH_NI = [(r"\b(?:NMC|NCM)" + H + r"(?:811|9\d\d|90\d*)", I), (r"\b811\b", 0), (r"8\s*:\s*1\s*:\s*1", 0),
           (r"Ni0?\.(?:8|9)\d*Co0?\.\d+Mn", 0), (r"Ni0?\.(?:8|9)\d*Mn0?\.\d+Co", 0),
           (r"high" + HS + r"nickel", I), (r"nickel" + HS + r"rich", I), (r"\bNi" + HS + r"rich", I), (r"\bhigh" + HS + r"Ni\b", I)]

COMP = {k: [re.compile(p, f) for p, f in v] for k, v in PAT.items()}
COMP_HI = [re.compile(p, f) for p, f in HIGH_NI]
CHEMS = ["VRLA", "PbC", "NiCd", "NiMH", "NiFe", "NiZn", "ZnAir", "ZEBRA", "NaS", "NaIon", "VRFB", "ZnBr",
         "LiPo", "LFP", "LMFP", "LMO", "LCO", "NMC", "NMC811", "NCA", "LTO", "SiAnode", "LiS", "SSB"]


def _hits(regs, text):
    return [m.group(0) for r in regs for m in [r.search(text)] if m]


def named(text):
    """Return dict chem -> list of matched strings for all chemistries named in text."""
    out = {}
    for c, regs in COMP.items():
        h = _hits(regs, text)
        if h:
            out[c] = h
    # NMC vs NMC811: high-nickel marker together with NMC/NCM naming => NMC811
    if "NMC" in out:
        hi = _hits(COMP_HI, text)
        explicit_811 = any(re.search(r"811|9\d\d|8\s*:\s*1\s*:\s*1|Ni0?\.[89]", h) for h in hi)
        if hi:
            out["NMC811"] = hi
            # keep NMC as well only if a low/mid-Ni grade is explicitly named too
            if not re.search(r"\b(?:NMC|NCM)" + H + r"(?:111|333|442|523|532|622)\b|1\s*:\s*1\s*:\s*1|5\s*:\s*3\s*:\s*2|5\s*:\s*2\s*:\s*3", text):
                del out["NMC"]
    # LMFP formulas/names are not LFP; LFP regexes are disjoint by construction, but 'LFP' acronym
    # inside an LMFP text is a genuine second naming and is kept.
    # ZEBRA ('sodium-nickel chloride') is not NiCd/NiZn etc. by construction.
    return out


_DASH = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d"), "-")
_SPACE = dict.fromkeys(map(ord, "\u00a0\u2009\u200a\u202f\u2002\u2003"), " ")
_SUB = {ord(a): b for a, b in zip("\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089", "0123456789")}


def normalise(text):
    """Map Unicode dashes to '-', Unicode spaces to ' ', subscript digits to ASCII (journal titles use Li\u2013S, LiMn\u2082O\u2084)."""
    return (text or "").translate(_DASH).translate(_SPACE).translate(_SUB).replace("\u200b", "")


def classify(title, abstract):
    """Names in title+abstract (after Unicode normalisation). Returns named_dict."""
    return named(normalise(title) + " . " + normalise(abstract))


if __name__ == "__main__":
    tests = {
        "Valve-regulated lead-acid battery": "VRLA", "Lead-carbon battery negative plate": "PbC",
        "Nickel-metal hydride storage battery": "NiMH", "Ni-MH battery": "NiMH", "nickel-iron battery electrode": "NiFe",
        "NiFe layered double hydroxide catalyst for zinc-air battery": "ZnAir", "Sodium-nickel chloride cell": "ZEBRA",
        "Sodium-sulfur battery": "NaS", "Sodium-ion battery cathode": "NaIon", "Vanadium redox flow battery": "VRFB",
        "Zinc-bromine flow battery": "ZnBr", "Lithium polymer battery": "LiPo", "LiFePO4 cathode": "LFP",
        "lithium manganese iron phosphate cathode": "LMFP", "LiMn0.6Fe0.4PO4": "LMFP", "LiMn2O4 spinel cathode": "LMO",
        "LiCoO2 cathode": "LCO", "NCM523 cathode": "NMC", "nickel-rich NCM811 cathode": "NMC811", "high-nickel NMC cathode": "NMC811",
        "NCA cathode material": "NCA", "Li4Ti5O12 anode": "LTO", "silicon-based negative electrode active material": "SiAnode",
        "Lithium-sulfur battery": "LiS", "All-solid-state lithium battery": "SSB", "solid electrolyte interphase on graphite": None,
        "lithium-ion battery": None, "beta-alumina solid electrolyte for sodium batteries": None,
        "sodium sulfate additive in the lead-acid electrolyte": None, "nanocrystalline cellulose (NCC) binder": None,
        "LiNi0.8Co0.1Mn0.1O2 Ni-rich cathode": "NMC811", "room-temperature sodium-sulfur battery": "NaS",
        "LiNi1/3Co1/3Mn1/3O2 cathode": "NMC", "UltraBattery for hybrid vehicles": "PbC", "zinc-bromine flow battery": "ZnBr",
        "Advances in Li\u2013S batteries": "LiS", "Safety in Ni-Rich Nmc Lithium-Ion Batteries": "NMC811", "Lfp Cells": "LFP", "Lead\u2010carbon battery": "PbC", "LiMn\u2082O\u2084 cathode": "LMO",
    }
    bad = 0
    for t, exp in tests.items():
        got = sorted(classify(t, ""))
        ok = (got == [] if exp is None else got == [exp])
        if not ok:
            bad += 1
            print("FAIL", t, got, exp)
    print("tests", len(tests), "fail", bad)
