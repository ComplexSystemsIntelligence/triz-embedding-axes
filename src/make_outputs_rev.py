"""Macros, tables and figures of the revised (v3) manuscript from results_rev/*.csv (run after the run_rev_* scripts)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from scipy.stats import spearmanr
import rev24 as R
from anchors import ANCHORS
from control_anchors import CONTROLS
if "apply_figure_style" in globals(): apply_figure_style(sizes=(8, 7, 6))
else: plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "font.family": "sans-serif"})
PL = lambda ax, l: ax.text(-0.16, 1.06, l, transform=ax.transAxes, fontsize=9, fontweight="bold")
W = 5.4; D = "results_rev/"; OUT = "results_rev/"
pr = pd.read_csv(D + "probe_rev.csv"); tf = pd.read_csv(D + "tfidf_rev.csv"); ax_ = pd.read_csv(D + "axes_rev.csv"); mt = pd.read_csv(D + "maxT_rev.csv")
sc = pd.read_csv(D + "scenarios_rev.csv"); ct = pd.read_csv(D + "controls_rev.csv"); lp = pd.read_csv(D + "anchor_lopo_rev.csv"); jt = pd.read_csv(D + "joint_rev.csv")
wa = pd.read_csv(D + "within_app_rev.csv"); cs = pd.read_csv(D + "cosines_rev.csv"); va = pd.read_csv(D + "valence_rev.csv"); mk = pd.read_csv(D + "masking_rev.csv")
ga = pd.read_csv(D + "gen_agreement_rev.csv"); sr = pd.read_csv(D + "subset_refit_rev.csv"); rl = pd.read_csv(D + "real_rev.csv"); scr = pd.read_csv(D + "screen_rev.csv")
srnd = pd.read_csv(D + "screen_random.csv"); sup = json.load(open(D + "support.json"))
GENS, CORPS, ENCS = R.GENS, R.CORPORA, R.ENCODERS
mac = {}
def f2(x): return f"{x:.2f}".replace("-", "\\ensuremath{-}")
def fp(p): return "{<}0.001" if p < 0.001 else "{=}" + f"{p:.3f}"
cnt = lambda s: str(int((s < 0.05).sum()))
# ---- probes
P1 = pr[pr.alpha == 1000.0]
for meth, nm in [("LOCO-adj-w", "Pr"), ("LOCO-w", "PrRaw"), ("LOFO-adj-w", "Lofo"), ("LOFO-w", "LofoRaw"), ("LOCO-adj", "PrUnw")]:
    for t in "AB":
        d = P1[(P1.method == meth) & (P1.target == t)]
        mac[f"Cnt{nm}{t}"] = cnt(d.p); mac[f"Cnt{nm}{t}w"] = cnt(d.p_within); mac[f"Med{nm}{t}"] = f2(d.rho.median())
        mac[f"Med{nm}{t}Ctl"] = f2(d[d.corpus == "controlled"].rho.median()); mac[f"MedConc{nm}{t}Ctl"] = f2(d[d.corpus == "controlled"].conc.median())
        mac[f"MedMae{nm}{t}Ctl"] = f2(d[d.corpus == "controlled"].mae.median()); mac[f"Null{nm}{t}"] = f2(d.null_mean.median())
for t in "AB":
    g = pr[(pr.method == "LOCO-adj-w") & (pr.target == t)].groupby("alpha").rho.median()
    for a, w in zip([10, 100, 1000, 10000], ["Ten", "Hundred", "Thousand", "TenThousand"]): mac[f"Alpha{w}{t}"] = f2(g[float(a)])
    # transductive vs fold-pure difference
best = lambda d: d.loc[d.groupby(["generator", "corpus", "encoder", "target"]).rho.idxmax()]
for meth, nm in [("context-only", "Ctx"), ("family-only", "Fam"), ("names-only", "Names")]:
    for t in "AB":
        d = best(pr[(pr.method == meth) & (pr.target == t) & (pr.corpus == "controlled")])
        mac[f"Base{nm}{t}"] = f2(d.rho.median()); mac[f"Base{nm}{t}Conc"] = f2(d.conc.median()); mac[f"Base{nm}{t}Mae"] = f2(d.mae.median())
for meth, nm in [("TF-IDF", "Tfidf"), ("TF-IDF-adj", "TfidfAdj")]:
    for t in "AB":
        d = tf[(tf.method == meth) & (tf.target == t) & (tf.alpha == 1.0)]
        mac[f"Base{nm}{t}"] = f2(d[d.corpus == "controlled"].rho.median()); mac[f"Base{nm}{t}Msk"] = f2(d[d.corpus == "masked"].rho.median())
        mac[f"Base{nm}{t}Conc"] = f2(d[d.corpus == "controlled"].conc.median()); mac[f"Cnt{nm}{t}w"] = cnt(d.p_within)
# ---- anchored axes
for adj, nm in [(False, "Raw"), (True, "Adj")]:
    for t in "AB":
        d = ax_[(ax_.adjusted == adj) & (ax_.target == t)]
        mac[f"Cnt{nm}{t}"] = cnt(d.p); mac[f"Cnt{nm}{t}w"] = cnt(d.p_within); mac[f"Cnt{nm}{t}wf"] = cnt(d.wf_p)
        mac[f"Med{nm}{t}WfConc"] = f2(d.wf_conc.median()); mac[f"MedLith{nm}{t}"] = f2(d.rho_lithium.median())
        for c in CORPS: mac[f"Med{nm}{t}{c.capitalize()}"] = f2(d[d.corpus == c].rho.median())
for t in "AB":
    for scope, s_ in [("primary (controlled)", "Prim"), ("all 24", "All")]:
        for null, n_ in [("full", ""), ("within", "w")]:
            d = mt[(mt.target == t) & (mt.scope == scope) & (mt.null == null)]
            mac[f"MaxT{s_}{t}{n_}"] = cnt(d.p_maxT); mac[f"Omni{s_}{t}{n_}"] = fp(d.p_omnibus.iloc[0]); mac[f"OmniMean{s_}{t}"] = f2(d.omnibus_mean.iloc[0])
SCN = {"excluding low-confidence": "Core", "measured commercial only": "Meas", "excluding overlapping categories": "Ovl", "lower ends": "Low",
       "upper ends": "High", "union midpoint (NMC B=5)": "Union", "alternative families": "Alt"}
for s_, n_ in SCN.items():
    for t in "AB":
        d = sc[(sc.scenario == s_) & (sc.target == t)]; mac[f"Scn{n_}{t}"] = cnt(d.p); mac[f"Scn{n_}{t}w"] = cnt(d.p_within); mac[f"ScnMed{n_}{t}"] = f2(d.rho.median())
mac["NMeas"] = str(len(R.MEASURED))
for c_, n_ in [("V", "Val"), ("F", "Form"), ("K", "Col")]:
    for t in "AB":
        d = ct[(ct.control == c_) & (ct.target == t)]; mac[f"Ctl{n_}{t}"] = cnt(d.p); mac[f"Ctl{n_}{t}w"] = cnt(d.p_within); mac[f"CtlMed{n_}{t}"] = f2(d.rho.median())
        mac[f"CtlCorr{n_}{t}"] = f2(d.rho_with_axis.median())
cp = cs.groupby("pair").cos
for pair, n_ in [("A-B", "AB"), ("A-V", "AV"), ("B-V", "BV"), ("A-K", "AK"), ("B-K", "BK"), ("A-F", "AF"), ("B-F", "BF")]:
    mac[f"CosMin{n_}"] = f2(cp.min()[pair]); mac[f"CosMax{n_}"] = f2(cp.max()[pair])
for t in "AB":
    d = lp[(lp.corpus == "controlled") & (lp.target == t)]
    mac[f"LopoMin{t}"] = f2(d.rho_drop.min()); mac[f"LopoMax{t}"] = f2(d.rho_drop.max()); mac[f"LopoMed{t}"] = f2(d.rho_drop.median())
    mac[f"SingleMin{t}"] = f2(d.rho_single.min()); mac[f"SingleMax{t}"] = f2(d.rho_single.max())
# ---- valence-orthogonalised
for t in "AB":
    d = va[va.target == t]; mac[f"Orth{t}"] = cnt(d.p_orth); mac[f"Orth{t}w"] = cnt(d.pw_orth); mac[f"OrthMed{t}Ctl"] = f2(d[d.corpus == "controlled"].rho_orth.median())
    mac[f"Partial{t}"] = cnt(d.p_partial); mac[f"PartialMed{t}"] = f2(d.partial.median())
dv = va[va.target == "A"]
mac["OrthRhoAB"] = f2(dv.rho_effAB_orth.median()); mac["OrthRecTrade"] = f2(dv.rec_tradeoff_orth.median()); mac["OrthJoint"] = f2(dv.joint_orth.median()); mac["OrthJointCnt"] = cnt(dv.joint_orth_p)
mac["OrthRhoABCtl"] = f2(dv[dv.corpus == "controlled"].rho_effAB_orth.median()); mac["OrthNegCnt"] = str(int((dv.rho_effAB_orth < 0).sum()))
# ---- joint
mac["RhoLabAB"] = f2(spearmanr(R.YA, R.YB)[0]); j1 = jt[jt.adjusted]
mac["NPairs"] = str(int(j1.n_pairs.iloc[0])); mac["NTrade"] = str(int(j1.n_tradeoff.iloc[0])); mac["NDom"] = str(int(j1.n_dom.iloc[0]))
for c in CORPS + ["all"]:
    d = j1 if c == "all" else j1[j1.corpus == c]; k = "All" if c == "all" else c.capitalize()
    mac[f"Joint{k}"] = f2(d.joint.median()); mac[f"JointCnt{k}"] = cnt(d.p); mac[f"JointNull{k}"] = f2(d.null_mean.median())
    mac[f"JointLo{k}"] = f2(d.ci_lo.median()); mac[f"JointHi{k}"] = f2(d.ci_hi.median()); mac[f"RecTrade{k}"] = f2(d.rec_tradeoff.median()); mac[f"RecDom{k}"] = f2(d.rec_dom.median())
    mac[f"PrecTrade{k}"] = f2(d.prec_tradeoff.median()); mac[f"RhoEffAB{k}"] = f2(d.rho_effAB.median()); mac[f"ParetoJ{k}"] = f2(d.pareto_jacc.median()); mac[f"ParetoCoreJ{k}"] = f2(d.pareto_core_jacc.median())
mac["RhoEffABPos"] = str(int((j1.rho_effAB > 0).sum())); mac["ParetoLab"] = j1.pareto_lab.iloc[0]
core = [R.CI[c] for c in R.CONCEPTS if c not in R.LOW_CONFIDENCE]; _pf = [R.CONCEPTS[core[i]] for i in sorted(R.pareto(R.YA[core], R.YB[core]))]; mac["ParetoLabCore"] = ", ".join(_pf[:-1]) + " and " + _pf[-1] if len(_pf) > 1 else _pf[0]
j0 = jt[~jt.adjusted]; mac["JointRawCtl"] = f2(j0[j0.corpus == "controlled"].joint.median()); mac["RhoEffABRawCtl"] = f2(j0[j0.corpus == "controlled"].rho_effAB.median())
# ---- within-application, support, masking, agreement, subsets
for app in ["CE", "EV", "GRID", "TOOLS", "UPS"]:
    for t in "AB":
        d = wa[(wa.app == app) & (wa.target == t) & (wa.corpus == "controlled")]; mac[f"App{app}{t}"] = f2(d.rho.median())
    mac[f"AppN{app}"] = str(int(wa[wa.app == app].n.iloc[0]))
mac["CellsObs"] = str(sup["cells_observed"]); mac["CellsPos"] = str(sup["cells_possible"]); mac["DesignRank"] = str(sup["design_rank"]); mac["DesignCols"] = str(sup["design_cols"])
m_ = mk[mk.corpus.isin(["controlled", "masked"])]
for c in ["controlled", "masked"]:
    d = m_[m_.corpus == c]; mac[f"ReId{c.capitalize()}"] = f"{100*d.acc_chemistry.median():.0f}"; mac[f"ReIdFam{c.capitalize()}"] = f"{100*d.acc_family.median():.0f}"
    mac[f"ReIdMin{c.capitalize()}"] = f"{100*d.acc_chemistry.min():.0f}"; mac[f"ReIdMax{c.capitalize()}"] = f"{100*d.acc_chemistry.max():.0f}"
for t in "AB":
    d = mk[mk.corpus == f"shift_{t}"]; mac[f"ShiftCard{t}"] = f2(d.card_r.median()); mac[f"ShiftEff{t}"] = f2(d.effect_rho.median())
    d = ga[ga.target == t]; mac[f"Agree{t}"] = f2(d.rho_all.median()); mac[f"AgreeFc{t}"] = f2(d.r_family_centred.median()); mac[f"AgreeRes{t}"] = f2(d.r_label_residuals.median())
    for k, w in [(10, "Ten"), (16, "Sixteen"), (20, "Twenty")]:
        d = sr[(sr.target == t) & (sr.corpus == "controlled") & (sr.k == k)]; mac[f"Sub{t}{w}"] = f"{100*d.detect.median():.0f}"
        mac[f"SubGtwo{t}{w}"] = f"{100*d[d.encoder=='gemini2'].detect.mean():.0f}"; mac[f"SubMax{t}{w}"] = f"{100*d.detect.max():.0f}"
# ---- real abstracts
ra = rl[(rl.subset == "all")]
mac["NReal"] = "477"; mac["NRealLMFP"] = "17"
for enc, e in zip(ENCS, ["GA", "GB", "MP", "QW"]):
    for axn, t in [("A", "A"), ("B", "B")]:
        for txt, tn in [("raw", ""), ("masked", "Msk")]:
            r_ = ra[(ra.encoder == enc) & (ra.axis == axn) & (ra.text == txt) & ra.adjusted].iloc[0]; mac[f"Real{e}{t}{tn}"] = f2(r_.rho); mac[f"Real{e}{t}{tn}p"] = fp(r_.p)
    r_ = ra[(ra.encoder == enc) & (ra.axis == "V") & (ra.target == "A") & (ra.text == "raw") & ra.adjusted].iloc[0]; mac[f"Real{e}VA"] = f2(r_.rho)
# ---- screening
sm = scr.groupby(["method", "corpus"])[["prec", "violations", "regret"]].mean()
for (meth, corp), r_ in sm.iterrows():
    k = re.sub(r"[^A-Za-z]", "", meth.title()) + corp.capitalize(); mac[f"Scr{k}"] = f2(r_.prec); mac[f"ScrViol{k}"] = f2(r_.violations)
mac["ScrRandom"] = f2(srnd.prec.mean()); mac["ScrViolRandom"] = f2(srnd.violations.mean())
assert all(re.fullmatch(r"[A-Za-z]+", k) for k in mac), [k for k in mac if not re.fullmatch(r"[A-Za-z]+", k)]
open(OUT + "results_macros_rev.tex", "w").write("% Auto-generated by make_outputs_rev.py from results_rev/*.csv; do not edit by hand.\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in sorted(mac.items())))
print("macros", len(mac))
# ---- care-stripped corpora and semantic leakage audit (audit values from leakage_audit.md of the audit sub-study)
st = pd.read_csv(D + "stripped_rev.csv")
for meth, nm in [("axis-adj", "Adj"), ("axis-raw", "Raw"), ("probe", "Pr"), ("TF-IDF", "Tfidf")]:
    for t in "AB":
        for corp, cn in [("controlled", "Ctl"), ("stripped", "Str")]:
            d = st[(st.method == meth) & (st.target == t) & (st.corpus == corp)]
            mac2 = {f"Strip{nm}{t}{cn}": f2(d.rho.median()), f"Strip{nm}{t}{cn}Cnt": cnt(d.p), f"Strip{nm}{t}{cn}Cntw": cnt(d.p_within)}
            mac.update(mac2)
mac["StripShare"] = "28"
mac.update({"AuditN": "480", "AuditArate": "1.1", "AuditBrate": "17.1", "AuditBstrict": "10.0", "AuditBclaude": "25.1", "AuditBgemini": "9.8",
            "AuditRhoB": "0.60", "AuditRhoBp": "0.002", "AuditKappaB": "0.48", "AuditManualAgree": "87.5", "AuditNmanual": "40",
            "RegenGemini": "198", "RegenClaude": "76", "StatedWithTerms": str(533 + 422)})
assert all(re.fullmatch(r"[A-Za-z]+", k) for k in mac)
open(OUT + "results_macros_rev.tex", "w").write("% Auto-generated by make_outputs_rev.py from results_rev/*.csv; do not edit by hand.\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in sorted(mac.items())))
print("macros (final)", len(mac))
