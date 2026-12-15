"""LaTeX tables of the revised manuscript: closest work, real-abstract check, screening task, exact p-values per setting,
pole sentences, source-level label evidence."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import rev24 as R
from anchors import ANCHORS
from control_anchors import CONTROLS
D = "results_rev/"; OUT = "results_rev/"
def esc(s):
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("~", r"$\sim$"), ("≥", r"$\geq$"), ("≤", r"$\leq$"), ("–", "--"), ("—", "---"), ("×", r"$\times$")]:
        s = s.replace(a, b)
    return s
pf = lambda p: "<.001" if p < 0.001 else f"{p:.3f}".lstrip("0")
rf = lambda r: f"{r:.2f}".replace("-", "$-$")
# ---- closest work
g = pd.read_csv("lit/gap_table.csv")
L = [r"\begin{tabular}{@{}>{\raggedright\arraybackslash}p{2.3cm}>{\raggedright\arraybackslash}p{2.2cm}>{\raggedright\arraybackslash}p{1.8cm}>{\raggedright\arraybackslash}p{2.0cm}>{\raggedright\arraybackslash}p{2.0cm}>{\raggedright\arraybackslash}p{2.0cm}@{}}",
     r"\toprule", r"Work & Input text & Unit of evaluation & Reference & Context control & Use \\", r"\midrule"]
for _, r in g.iterrows():
    name = re.sub(r"\s*\(.*\)", "", r.work); keys = str(r.bibkey).replace(" ", "")
    w = f"{esc(name)} \\cite{{{keys}}}" if keys != "--" else r"\textit{This study}"
    L.append(f"{w} & {esc(r.input_text)} & {esc(r.unit_of_evaluation)} & {esc(r.reference_labels)} & {esc(r.context_control)} & {esc(r.downstream_task)} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; open(OUT + "tab_gap.tex", "w").write("\n".join(L) + "\n")
# ---- real abstracts
rl = pd.read_csv(D + "real_rev.csv"); rl = rl[(rl.subset == "all") & rl.adjusted]
EN = {"gemini001": "gemini-embedding-001", "gemini2": "gemini-embedding-2", "mpnet": "all-mpnet-base-v2", "qwen3_06b": "Qwen3-Embedding-0.6B"}
def cell(d):
    r = d.iloc[0]; s = rf(r.rho); s = f"\\textbf{{{s}}}" if r.p < 0.05 else s
    return s + ("$^{\\dagger}$" if r.p_within < 0.05 else "")
L = [r"\begin{tabular}{@{}lccccc@{}}", r"\toprule", r" & \multicolumn{2}{c}{Specific-energy axis} & \multicolumn{2}{c}{Robustness axis} & Valence axis \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-6}", r"Encoder & text & names masked & text & names masked & vs.\ $A$ \\", r"\midrule"]
for e in R.ENCODERS:
    s = rl[rl.encoder == e]
    L.append(f"{EN[e]} & {cell(s[(s.axis=='A')&(s.text=='raw')])} & {cell(s[(s.axis=='A')&(s.text=='masked')])} & {cell(s[(s.axis=='B')&(s.text=='raw')])} & {cell(s[(s.axis=='B')&(s.text=='masked')])} & {cell(s[(s.axis=='V')&(s.target=='A')&(s.text=='raw')])} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; open(OUT + "tab_real.tex", "w").write("\n".join(L) + "\n")
# ---- screening
sc = pd.read_csv(D + "screen_rev.csv"); rnd = pd.read_csv(D + "screen_random.csv")
order = [("family only", "Family only"), ("context only", "Context only"), ("names only", "Names only"), ("TF-IDF", "TF--IDF"),
         ("embedding", "Embedding probe"), ("embedding (context removed)", "Embedding probe, context removed")]
L = [r"\begin{tabular}{@{}lcccc@{}}", r"\toprule", r" & \multicolumn{2}{c}{Shortlist precision} & \multicolumn{2}{c}{Ineligible picks per shortlist} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}", r"Predictor & controlled & names masked & controlled & names masked \\", r"\midrule"]
for k, nm in order:
    a = sc[(sc.method == k) & (sc.corpus == "controlled")]; b = sc[(sc.method == k) & (sc.corpus == "masked")]
    L.append(f"{nm} & {a.prec.mean():.2f} & {b.prec.mean():.2f} & {a.violations.mean():.2f} & {b.violations.mean():.2f} \\\\")
L.append(f"Random ranking & \\multicolumn{{2}}{{c}}{{{rnd.prec.mean():.2f}}} & \\multicolumn{{2}}{{c}}{{{rnd.violations.mean():.2f}}} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]; open(OUT + "tab_screen.tex", "w").write("\n".join(L) + "\n")
# ---- exact p-values per setting
pr = pd.read_csv(D + "probe_rev.csv"); pr = pr[(pr.method == "LOCO-adj-w") & (pr.alpha == 1000.0)]
ax = pd.read_csv(D + "axes_rev.csv"); ax = ax[ax.adjusted]; mt = pd.read_csv(D + "maxT_rev.csv"); mt = mt[mt.null == "full"]
GN = {"gemini": "Gemini", "claude": "Claude"}; CN = {"controlled": "controlled", "masked": "masked", "explicit": "stated"}
EN2 = {"gemini001": "G1", "gemini2": "G2", "mpnet": "MP", "qwen3_06b": "QW"}
L = [r"\begin{tabular}{@{}lll*{4}{r@{\hspace{3pt}}l}@{}}", r"\toprule",
     r" & & & \multicolumn{4}{c}{Probe, context removed} & \multicolumn{4}{c}{TRIZ axis, context-adjusted} \\", r"\cmidrule(lr){4-7}\cmidrule(lr){8-11}",
     r"Gen. & Corpus & Enc. & \multicolumn{2}{c}{$A$} & \multicolumn{2}{c}{$B$} & \multicolumn{2}{c}{$A$} & \multicolumn{2}{c}{$B$} \\", r"\midrule"]
for g_ in R.GENS:
    for c in R.CORPORA:
        for i, e in enumerate(R.ENCODERS):
            cells = []
            for src in ("probe", "axis"):
                for t in "AB":
                    if src == "probe": r = pr[(pr.generator == g_) & (pr.corpus == c) & (pr.encoder == e) & (pr.target == t)].iloc[0]; extra = ""
                    else:
                        r = ax[(ax.generator == g_) & (ax.corpus == c) & (ax.encoder == e) & (ax.target == t)].iloc[0]
                        m = mt[(mt.target == t) & (mt.setting == f"{g_}|{c}|{e}") & (mt.scope == ("primary (controlled)" if c == "controlled" else "all 24"))].iloc[0]; extra = f"/{pf(m.p_maxT)}"
                    cells.append(f"{rf(r.rho)} & {{\\tiny {pf(r.p)}/{pf(r.p_within)}{extra}}}")
            L.append(f"{GN[g_] if (c == 'controlled' and i == 0) else ''} & {CN[c] if i == 0 else ''} & {EN2[e]} & " + " & ".join(cells) + r" \\")
        L.append(r"\addlinespace[1pt]")
L[-1] = r"\bottomrule"; L.append(r"\end{tabular}"); open(OUT + "tab_results_rev.tex", "w").write("\n".join(L) + "\n")
# ---- pole sentences
L = [r"\begin{tabular}{@{}l>{\raggedright\arraybackslash}p{6.0cm}>{\raggedright\arraybackslash}p{6.0cm}@{}}", r"\toprule", r"Pair & High pole & Low pole \\", r"\midrule"]
for nm, src in [("Specific energy ($A$)", ANCHORS["A"]), ("Cycle-life robustness ($B$)", ANCHORS["B"]), ("Valence control ($V$)", CONTROLS["V"]),
                ("Formality control ($F$)", CONTROLS["F"]), ("Colour control ($K$)", CONTROLS["K"])]:
    L.append(f"\\multicolumn{{3}}{{@{{}}l}}{{\\textit{{{nm}}}}} \\\\")
    for i, (h, l) in enumerate(zip(src["high"], src["low"])): L.append(f"{i+1} & {esc(h)} & {esc(l)} \\\\")
    L.append(r"\addlinespace[2pt]")
L[-1] = r"\bottomrule"; L.append(r"\end{tabular}"); open(OUT + "tab_anchors.tex", "w").write("\n".join(L) + "\n")
# ---- source-level evidence
ev = pd.read_csv("lit/battery_label_evidence_24.csv")
def rng(a, b):
    if pd.isna(a) and pd.isna(b): return "--"
    if pd.isna(b) or a == b: return f"{a:g}"
    return f"{a:g}--{b:g}"
L = [r"\begin{longtable}{@{}>{\raggedright\arraybackslash}p{1.9cm}cc>{\raggedright\arraybackslash}p{2.3cm}>{\raggedright\arraybackslash}p{3.7cm}>{\raggedright\arraybackslash}p{1.8cm}@{}}",
     r"\caption{Source-level evidence behind the labels of Table~\ref{tab:labels}. Values as reported by each source (Wh\,kg$^{-1}$ and cycles); the locator gives the table, figure or section used. A single value with no range denotes a point estimate or a lower bound as stated by the source.}\label{tab:evidence}\\",
     r"\toprule", r"Chemistry & Wh\,kg$^{-1}$ & Cycles & Source & Locator and note & Value type \\", r"\midrule", r"\endfirsthead",
     r"\toprule", r"Chemistry & Wh\,kg$^{-1}$ & Cycles & Source & Locator and note & Value type \\", r"\midrule", r"\endhead", r"\bottomrule", r"\endfoot"]
for _, r in ev.iterrows():
    loc = esc(str(r.where_in_source) if not pd.isna(r.where_in_source) else ""); note = esc(str(r.note)) if not pd.isna(r.note) else ""
    txt = re.sub(r"\s*(Full text read|Abstract only|Read in full)[^.;]*[.;]?", "", (loc + ("; " + note if note else ""))).strip(" ;")
    txt = txt.replace("/", "/\\allowbreak ")
    if len(txt) > 170: txt = txt[:167].rsplit(" ", 1)[0] + "\\ldots"
    L.append(f"{esc(r.chemistry)} & {rng(r.specific_energy_Wh_per_kg_low, r.specific_energy_Wh_per_kg_high)} & {rng(r.cycle_life_low, r.cycle_life_high)} & \\cite{{{r.source_bibkey}}} & {txt} & {esc(r.value_type)} \\\\")
L.append(r"\end{longtable}"); open(OUT + "tab_evidence.tex", "w").write("\n".join(L) + "\n")
print("tables written")
