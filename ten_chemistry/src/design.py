"""Experimental design: concepts, labels, feasibility matrix, duty profiles, styles, architecture focus."""
import itertools

CONCEPTS = {  # key: (display name used in prompts, family)
    "VRLA":  ("valve-regulated lead-acid (VRLA)", "aqueous"),
    "NiCd":  ("nickel-cadmium (NiCd)", "aqueous"),
    "NiMH":  ("nickel-metal hydride (NiMH)", "aqueous"),
    "ZEBRA": ("ZEBRA sodium-nickel chloride", "molten-salt"),
    "LiPo":  ("lithium-polymer (Li-polymer, pouch)", "lithium"),
    "LFP":   ("lithium iron phosphate (LFP) lithium-ion", "lithium"),
    "LMO":   ("lithium manganese oxide (LMO) lithium-ion", "lithium"),
    "LCO":   ("lithium cobalt oxide (LCO) lithium-ion", "lithium"),
    "NMC":   ("lithium nickel manganese cobalt oxide (NMC) lithium-ion", "lithium"),
    "NCA":   ("lithium nickel cobalt aluminium oxide (NCA) lithium-ion", "lithium"),
}

APPS = {
    "CE":    "consumer electronics (phones, laptops, handheld devices)",
    "EV":    "electric vehicle traction (cars, buses, forklifts)",
    "GRID":  "grid-scale stationary energy storage",
    "UPS":   "uninterruptible power supply and backup power",
    "TOOLS": "power tools and other high-power portable devices",
}

FEASIBLE = {
    "VRLA":  ["UPS", "GRID", "EV"],
    "NiCd":  ["TOOLS", "UPS"],
    "NiMH":  ["CE", "EV", "TOOLS"],
    "ZEBRA": ["EV", "GRID", "UPS"],
    "LiPo":  ["CE", "EV"],
    "LFP":   ["EV", "GRID", "UPS", "TOOLS"],
    "LMO":   ["EV", "TOOLS"],
    "LCO":   ["CE", "EV"],
    "NMC":   ["EV", "GRID", "TOOLS"],
    "NCA":   ["EV", "CE"],
}

DUTY = {
    "D1": "repeated high-current bursts",
    "D2": "deep daily cycling",
    "D3": "standby with rare discharge (float or backup service)",
}

STYLE = {
    "S1": "narrative",
    "S2": "spec",
}

FOCUS = {
    "F1": "the thermal design, enclosure and mechanical integration of the pack",
    "F2": "the monitoring, protection, charging control and maintenance of the pack",
}

def design_rows():
    rows = []
    for c, apps in FEASIBLE.items():
        for a, d, s, f in itertools.product(apps, DUTY, STYLE, FOCUS):
            rows.append(dict(concept=c, app=a, duty=d, style=s, focus=f))
    for i, r in enumerate(rows):
        r["card_id"] = f"{r['concept']}_{r['app']}_{r['duty']}_{r['style']}_{r['focus']}"
    return rows

if __name__ == "__main__":
    print(len(design_rows()))
