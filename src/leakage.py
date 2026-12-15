"""Final leakage check used for all reported corpora: blocked vocabulary of generate_cards.FORB_RE, with
(a) the chemistry name NMC811 exempted from the digit rule and (b) 'heavy' allowed in mechanical and
duty compounds (heavy-duty/-gauge, heavy terminal/copper/tie, heavy lifting/load/loads/loading/use/work)."""
import re
NAME_RE = re.compile(r"\b(?:NMC|NCM)[\s-]?811\b", re.I)
BLOCKED = [r"\d", r"energy[- ]density", r"specific energy", r"gravimetric", r"volumetric", r"\bk?wh\b", r"\bmah\b",
           r"cycle[- ]life", r"number of cycles", r"cycle count", r"life ?span", r"service life", r"long[- ]li(fe|ved)",
           r"longevity", r"durab", r"\bcosts?\b", r"cheap", r"expensive", r"\bprice", r"afford", r"lightweight",
           r"\bheavy\b(?![- ](duty|gauge|terminal|copper|tie|lifting|loads?|loading|use|work))"]
CONTROLLED_RE = re.compile("|".join(BLOCKED), re.I)
EXPLICIT_RE = re.compile(r"\d")
def leak_free(text, mode="controlled"):
    t = NAME_RE.sub("", text or "")
    return bool(text) and not (CONTROLLED_RE if mode == "controlled" else EXPLICIT_RE).search(t)
