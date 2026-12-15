"""Analysis of the semantic leakage audit: inter-annotator kappa, cue rates per generator and chemistry,
chemistry-level polarity scores vs ordinal labels (Spearman), manual-check agreement.
Inputs: sample480.csv, ann_claude.jsonl, ann_gemini.jsonl, manual40_codes.csv, labels24.py (+ labels.py).
Outputs: leakage_audit.csv, leakage_audit_summary.csv, audit_numbers.json (values quoted in leakage_audit.md)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from labels24 import LABELS

F = ["A_cue", "A_polarity", "B_cue", "B_polarity", "identity_cue", "app_cue"]
SCORE = {"high": 1, "low": -1, "mixed": 0, "na": 0}

def kappa(a, b):
    a, b = pd.Series(a).astype(str).values, pd.Series(b).astype(str).values
    cats = sorted(set(a) | set(b)); po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan, po

S = pd.read_csv("sample480.csv")
ann = {n: pd.read_json(f"ann_{n}.jsonl", lines=True).drop_duplicates("uid", keep="last").set_index("uid")
       for n in ["claude", "gemini"]}
D = S.set_index("uid")
for n, a in ann.items():
    for f in F + ["A_evidence", "B_evidence"]:
        D[f"{n}_{f}"] = a[f]
assert D[[f"claude_{f}" for f in F] + [f"gemini_{f}" for f in F]].notna().all().all(), "missing annotations"
for n in ann:   # enforce rubric consistency: polarity na iff cue none
    for p in "AB":
        D.loc[D[f"{n}_{p}_cue"] == "none", f"{n}_{p}_polarity"] = "na"
for f in F:
    D[f"cons_{f}"] = np.where(D[f"claude_{f}"] == D[f"gemini_{f}"], D[f"claude_{f}"], None)
man = pd.read_csv("manual40_codes.csv").set_index("uid")
for f in F:
    D[f"manual_{f}"] = man[f]
D = D.reset_index()
D.drop(columns=["text"]).assign(text=D.text).to_csv("leakage_audit.csv", index=False)

out, rows = {}, []
# 1. inter-annotator agreement
for f in F:
    k, po = kappa(D[f"claude_{f}"], D[f"gemini_{f}"])
    rows.append(dict(table="kappa_llm", field=f, group="all", source="claude_vs_gemini", value=k, agree=po, n=len(D)))
# 2. manual agreement
M = D[D.manual_A_cue.notna()]
for f in F:
    for n in ["claude", "gemini"]:
        k, po = kappa(M[f"manual_{f}"], M[f"{n}_{f}"])
        rows.append(dict(table="kappa_manual", field=f, group="manual40", source=f"manual_vs_{n}", value=k, agree=po, n=len(M)))
# 3. cue rates
IND = {"A_any": ("A_cue", lambda s: s != "none"), "A_indirect": ("A_cue", lambda s: s == "indirect"),
       "A_direct": ("A_cue", lambda s: s == "direct"), "B_any": ("B_cue", lambda s: s != "none"),
       "B_indirect": ("B_cue", lambda s: s == "indirect"), "B_direct": ("B_cue", lambda s: s == "direct"),
       "identity_yes": ("identity_cue", lambda s: s == "yes"), "app_yes": ("app_cue", lambda s: s == "yes")}
def rates(G, level, group):
    for m, (f, fn) in IND.items():
        for src in ["cons", "claude", "gemini"]:
            s = G[f"{src}_{f}"].dropna()
            rows.append(dict(table=f"rate_{level}", field=m, group=group, source=src,
                             value=fn(s).mean() if len(s) else np.nan, n=len(s)))
rates(D, "overall", "all")
for g, G in D.groupby("generator"):
    rates(G, "generator", g)
for (g, c), G in D.groupby(["generator", "concept"]):
    rates(G, "chemistry", f"{g}:{c}")
for c, G in D.groupby("concept"):
    rates(G, "chemistry", f"pooled:{c}")
# 4. chemistry-level polarity score vs labels
def chem_scores(G, src, p):
    # consensus columns are None where annotators disagree on polarity; those cards are left out of the mean
    col = f"{src}_{p}_polarity"
    return G.dropna(subset=[col]).groupby("concept")[col].apply(lambda s: s.map(SCORE).mean())
lab = pd.DataFrame(LABELS, index=["A", "B"]).T
for gen in ["pooled", "claude", "gemini"]:
    G = D if gen == "pooled" else D[D.generator == gen]
    for src in ["cons", "claude", "gemini"]:
        for p in "AB":
            sc = chem_scores(G, src, p).reindex(lab.index)
            for target in "AB":
                ok = sc.notna()
                if sc[ok].nunique() > 1:
                    r, pv = spearmanr(sc[ok], lab.loc[ok, target])
                else:
                    r, pv = np.nan, np.nan
                rows.append(dict(table="spearman", field=f"score_{p}_vs_label_{target}", group=gen, source=src,
                                 value=r, p=pv, n=int(ok.sum()), nonzero=int((sc[ok] != 0).sum())))
            for c, v in sc.items():
                rows.append(dict(table="chem_score", field=f"score_{p}", group=f"{gen}:{c}", source=src, value=v))

# 5. sensitivity: B cues whose evidence is a bare care instruction without a stated ageing consequence -> none
import re
INSTR = re.compile(r"^\W*(avoid|keep|prevent|store|do not|never|restrict|strict avoidance|periodic|users should|"
                   r"maintain|follow|limit|charge only)", re.I)
CONSEQ = re.compile(r"preserv|degrad|fade|fading|\blife\b|wear|shorten|capacity loss|damage|integrity|reversib|"
                    r"aging|ageing|lasts?\b|tolerat|replace|retire|endur|robust|withstand|years", re.I)
def instr_only(e):
    e = e if isinstance(e, str) else ""
    return bool(INSTR.search(e)) and not CONSEQ.search(e)
D["B_instr_only"] = D.claude_B_evidence.map(instr_only) & D.gemini_B_evidence.map(instr_only)
for src in ["cons", "claude", "gemini"]:
    D[f"strict_{src}_B_polarity"] = np.where(D.B_instr_only & D[f"{src}_B_polarity"].notna(), "na", D[f"{src}_B_polarity"])
    D.loc[D[f"{src}_B_polarity"].isna(), f"strict_{src}_B_polarity"] = None
    s = D[f"{src}_B_cue"].dropna()
    rows.append(dict(table="rate_overall", field="B_any_strict", group="all", source=src,
                     value=((D[f"{src}_B_cue"] != "none") & ~D.B_instr_only)[D[f"{src}_B_cue"].notna()].mean(), n=len(s)))
    for gen in ["pooled", "claude", "gemini"]:
        G = D if gen == "pooled" else D[D.generator == gen]
        sc = chem_scores(G, f"strict_{src}", "B").reindex(lab.index); ok = sc.notna()
        for target in "AB":
            r, pv = spearmanr(sc[ok], lab.loc[ok, target]) if sc[ok].nunique() > 1 else (np.nan, np.nan)
            rows.append(dict(table="spearman_strict", field=f"score_B_vs_label_{target}", group=gen, source=src,
                             value=r, p=pv, n=int(ok.sum()), nonzero=int((sc[ok] != 0).sum())))
out["n_instr_only_cons"] = int((D.B_instr_only & (D.cons_B_cue == "indirect")).sum())
out["n_cons_B_indirect"] = int((D.cons_B_cue == "indirect").sum())
# 6. full-corpus lexical probe of phrases surfaced by the audit (all leak-free controlled cards)
from leakage import leak_free
PHR = {"heavy_compound": r"\bheavy[- ](duty|gauge)", "compact": r"\bcompact", "space_optimised": r"space[- ](optimi|saving|efficien)|internal volume|space utili",
       "avoid_deep_discharge": r"(avoid|prevent|keep out of|restrict)\w*[^.;\n]{0,40}deep[- ]?(over-?)?discharg|over-?discharg",
       "degradation_word": r"degrad|capacity fade|fades?\b|wear", "tolerance_word": r"toleran|tolerate|withstand"}
for g in ["claude", "gemini"]:
    C = pd.read_csv(f"cards24_{g}_controlled.csv"); C = C[C.text.map(leak_free)]
    for ph, rx in PHR.items():
        rate = C.groupby("concept").text.apply(lambda t: t.str.contains(rx, case=False, regex=True).mean()).reindex(lab.index)
        for target in "AB":
            r, pv = spearmanr(rate, lab[target]) if rate.nunique() > 1 else (np.nan, np.nan)
            rows.append(dict(table="lexical_probe", field=f"{ph}_vs_label_{target}", group=g, source="regex",
                             value=r, p=pv, n=len(C), overall_rate=C.text.str.contains(rx, case=False, regex=True).mean()))
R = pd.DataFrame(rows)
R.to_csv("leakage_audit_summary.csv", index=False)
D.drop(columns=["text"]).assign(text=D.text).to_csv("leakage_audit.csv", index=False)
json.dump(out, open("audit_numbers.json", "w"))
print(out)
print(R[R.table.isin(["spearman_strict", "lexical_probe"]) | (R.field == "B_any_strict")].round(3).to_string())
print(R[R.table.isin(["kappa_llm", "kappa_manual"])].round(3).to_string())
print(R[(R.table == "rate_generator") | (R.table == "rate_overall")].pivot_table(index=["field"], columns=["group", "source"], values="value").round(3).to_string())
print(R[R.table == "spearman"].round(3).to_string())
