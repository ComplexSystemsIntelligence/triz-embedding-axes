"""Figures 2-5, LaTeX tables and macros of the 24-chemistry study from results24/ (run after run24, run24_resid, power24)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "s24")
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, NullFormatter
from scipy.stats import spearmanr
import analysis24 as A24
from labels24 import LABELS, REP, LOW_CONFIDENCE
from design24 import FAMILY, FEASIBLE
B = "s24/" if os.path.exists("s24/results24") else ""
if "apply_figure_style" in globals(): apply_figure_style(sizes=(8, 7, 6))
else: plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
PL = globals().get("panel_letter", lambda ax, l: ax.text(-0.18, 1.06, l, transform=ax.transAxes, fontsize=9, fontweight="bold"))
W = 5.4
S = pd.read_csv(B + "results24/summary24.csv"); R = pd.read_csv(B + "results24/resid_probe24.csv"); P = pd.read_csv(B + "results24/power24.csv")
NM = pd.read_csv(B + "results24/names24.csv"); EF = json.load(open(B + "results24/effects24.json"))
M = S.merge(R, on=["generator", "corpus", "encoder"])
gens, corps, encs = ["gemini", "claude"], ["controlled", "masked", "explicit"], ["gemini001", "gemini2", "mpnet", "qwen3_06b"]
sel = lambda g, c, e: M[(M.generator == g) & (M.corpus == c) & (M.encoder == e)].iloc[0]

# ---- Figure 2: PCA structure
df = pd.read_csv(B + "data24/cards24_gemini_controlled.csv"); X = np.load(B + "data24/emb24_gemini001.npz")["gemini_controlled"].astype(float)
Z, ev = A24.pca_scores(X); R2 = A24.r2_table(Z, df, ["concept", "app", "duty", "style", "focus"])
pl = A24.pca_plane_test(Z, df, LABELS, (df["style"] == "S2").astype(int).values, n=2000, rng=np.random.default_rng(3))
k = np.arange(1, 11)
fig = plt.figure(figsize=(W, 2.5)); gs = fig.add_gridspec(1, 3, width_ratios=[0.7, 1.6, 1.0], wspace=0.75)
a1, a2, a3 = [fig.add_subplot(gs[0, i]) for i in range(3)]
a1.bar(k, ev[:10] * 100, color="#7F7F7F", width=0.7); a1.set_xlabel("Component"); a1.set_ylabel("Explained variance (%)"); a1.set_xticks([1, 5, 10]); a1.set_title("Spread out", loc="left")
Mh = R2.T.values; a2.imshow(Mh, cmap="Greys", vmin=0, vmax=1, aspect="auto")
for i in range(Mh.shape[0]):
    for j in range(Mh.shape[1]): a2.text(j, i, f"{100*Mh[i,j]:.0f}", ha="center", va="center", fontsize=5, color="white" if Mh[i, j] > 0.55 else "black")
a2.set_xticks(range(10)); a2.set_xticklabels([str(i) for i in k]); a2.set_yticks(range(5)); a2.set_yticklabels(["Chemistry", "Application", "Duty", "Style", "Emphasis"])
a2.set_xlabel(r"Component ($R^2$, %)"); a2.set_title("Chemistry dominates", loc="left")
for s_ in a2.spines.values(): s_.set_visible(False)
a3.axhspan(0, pl["q95"], color="#BBBBBB", alpha=0.35, lw=0)
a3.plot(k, np.abs(pl["rA"]), "-o", color="#E69F00", ms=3, lw=1.1, label="A"); a3.plot(k, np.abs(pl["rB"]), "-s", color="#0072B2", ms=3, lw=1.1, label="B")
a3.text(0.7, pl["q95"] + 0.015, "95% chance band", ha="left", va="bottom", fontsize=6, color="#555555")
a3.set_xticks([1, 5, 10]); a3.set_xlabel("Component"); a3.set_ylabel(r"Card-level $|\rho|$"); a3.set_ylim(0, 0.95); a3.set_xlim(0.4, 10.6)
a3.legend(frameon=False, loc="upper right", fontsize=6, ncol=2, handlelength=1.5); a3.set_title("Only A exceeds chance", loc="left")
for ax, l in zip([a1, a2, a3], "abc"): PL(ax, l)
fig.savefig(B + "fig_pca24.pdf", bbox_inches="tight"); fig.savefig(B + "fig_pca24.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ---- Figure 3: results grid
enc_short = {"gemini001": "G1", "gemini2": "G2", "mpnet": "MP", "qwen3_06b": "QW"}
order = [(g, c, e) for g in gens for c in corps for e in encs]
rows = [("rlocoA", "Probe, A"), ("rlocoB", "Probe, B"), ("adjA", "Axis, A"), ("adjB", "Axis, B")]
V = np.array([[sel(*o)[kk] for o in order] for kk, _ in rows]); Pv = np.array([[sel(*o)[kk + "_p"] for o in order] for kk, _ in rows])
Pw = np.array([[sel(*o)[kk + "_pw"] for o in order] for kk, _ in rows])
fig, ax = plt.subplots(figsize=(W, 1.95)); im = ax.imshow(V, cmap="PuOr_r", norm=TwoSlopeNorm(0, -1, 1), aspect="auto")
for i in range(V.shape[0]):
    for j in range(V.shape[1]):
        col = "white" if abs(V[i, j]) > 0.6 else "black"
        ax.text(j, i - 0.12, f"{V[i,j]:.2f}".replace("0.", ".").replace("-.", "\u2212."), ha="center", va="center", fontsize=4.6, color=col, fontweight="bold" if Pv[i, j] < 0.05 else "normal")
        mk = ("*" if Pv[i, j] < 0.05 else "") + ("\u2020" if Pw[i, j] < 0.05 else "")
        if mk: ax.text(j, i + 0.28, mk, ha="center", va="center", fontsize=4.6, color=col)
ax.set_yticks(range(4)); ax.set_yticklabels([r for _, r in rows]); ax.set_xticks(range(24)); ax.set_xticklabels([enc_short[e] for (_, _, e) in order], fontsize=5)
for x in [3.5, 7.5, 15.5, 19.5]: ax.axvline(x, color="white", lw=1.2)
ax.axvline(11.5, color="black", lw=1.2)
for k_, (g, c) in enumerate([(g, c) for g in gens for c in corps]):
    ax.text(k_ * 4 + 1.5, -0.85, {"controlled": "controlled", "masked": "names masked", "explicit": "stated"}[c], ha="center", va="bottom", fontsize=5.5)
for k_, g in enumerate(gens): ax.text(k_ * 12 + 5.5, -1.45, {"gemini": "Gemini-written cards", "claude": "Claude-written cards"}[g], ha="center", va="bottom", fontsize=6.5)
for s_ in ax.spines.values(): s_.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.set_label(r"Concept-level $\rho$", fontsize=6); cb.ax.tick_params(labelsize=5)
fig.savefig(B + "fig_grid24.pdf", bbox_inches="tight"); fig.savefig(B + "fig_grid24.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- Figure 4: power
CC = {"controlled": "#0072B2", "masked": "#E69F00", "explicit": "#009E73"}; LBL = {"controlled": "controlled", "masked": "names masked", "explicit": "properties stated"}
fig, axs = plt.subplots(1, 2, figsize=(W, 2.2), sharey=True, gridspec_kw=dict(wspace=0.08))
for ax, t, ttl in [(axs[0], "A", "Specific energy (A)"), (axs[1], "B", "Cycle-life robustness (B)")]:
    for corp in corps:
        sub = P[(P.target == t) & (P.corpus == corp)]
        for _, d in sub.groupby(["generator", "encoder"]): ax.plot(d.k, d.detect, color=CC[corp], lw=0.5, alpha=0.25)
        m = sub.groupby("k").detect.mean(); ax.plot(m.index, m.values, "-o", color=CC[corp], ms=3, lw=1.6, label=LBL[corp])
    ax.axvline(10, color="#999999", ls=":", lw=0.8); ax.set_xticks([6, 8, 10, 12, 16, 20, 24]); ax.set_xlabel("Number of chemistries"); ax.set_title(ttl, loc="left"); ax.set_ylim(-0.03, 1.03)
axs[0].set_ylabel("Detection rate (p < 0.05)"); axs[1].legend(frameon=False, loc="upper left", fontsize=6)
for a, l in zip(axs, "ab"): PL(a, l)
fig.savefig(B + "fig_power24.pdf", bbox_inches="tight"); fig.savefig(B + "fig_power24.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ---- Figure 5: maps
from adjustText import adjust_text
FAMC = {"lead": "#7F7F7F", "aqueous": "#E69F00", "sodium": "#CC79A7", "flow": "#009E73", "lithium": "#56B4E9", "lithium-metal": "#0072B2"}
FAMM = {"lead": "s", "aqueous": "s", "sodium": "D", "flow": "^", "lithium": "o", "lithium-metal": "o"}
DISP = {c: c for c in LABELS}; DISP.update({"LiPo": "Li-poly", "SiAnode": "Si-anode", "ZnAir": "Zn-air", "NaIon": "Na-ion", "ZnBr": "Zn-Br", "PbC": "Pb-C", "SSB": "Solid-state", "LiS": "Li-S"})
concepts = sorted(LABELS)
def draw(ax, xs, ys):
    T = []
    for c in concepts:
        ax.scatter(xs[c], ys[c], s=14, marker=FAMM[FAMILY[c]], color=FAMC[FAMILY[c]], edgecolor="black", lw=0.4, zorder=3)
        T.append(ax.text(xs[c], ys[c], DISP[c], fontsize=4.8, color="#333333"))
    return T
fig, axs = plt.subplots(1, 3, figsize=(W, 2.75), gridspec_kw=dict(wspace=0.36))
Ts = [draw(axs[0], {c: REP[c][0] for c in concepts}, {c: REP[c][1] for c in concepts})]
axs[0].set_xscale("log"); axs[0].set_yscale("log")
axs[0].yaxis.set_major_locator(FixedLocator([300, 1000, 3000, 10000])); axs[0].set_yticklabels(["300", "1k", "3k", "10k"]); axs[0].yaxis.set_minor_formatter(NullFormatter())
axs[0].xaxis.set_major_locator(FixedLocator([30, 100, 300])); axs[0].set_xticklabels(["30", "100", "300"]); axs[0].xaxis.set_minor_formatter(NullFormatter())
axs[0].set_xlabel("Wh/kg"); axs[0].set_ylabel("Cycle life"); axs[0].set_title("Literature", loc="left"); axs[0].margins(0.14)
for ax, corp, ttl in [(axs[1], "controlled", "Claude cards"), (axs[2], "explicit", "Claude cards, stated")]:
    xa = pd.Series(EF[f"claude|{corp}|gemini2|A"]); xb = pd.Series(EF[f"claude|{corp}|gemini2|B"])
    Ts.append(draw(ax, (xa / xa.std()).to_dict(), (xb / xb.std()).to_dict())); m = sel("claude", corp, "gemini2")
    ax.text(0.03, 0.03, rf"$\rho_A$={m['adjA']:.2f}, $\rho_B$={m['adjB']:.2f}", transform=ax.transAxes, fontsize=6, va="bottom")
    ax.set_xlabel("Energy axis (z)"); ax.set_title(ttl, loc="left"); ax.margins(0.16)
    ax.axhline(0, color="#CCCCCC", lw=0.6, zorder=0); ax.axvline(0, color="#CCCCCC", lw=0.6, zorder=0)
axs[1].set_ylabel("Robustness axis (z)")
for ax, T in zip(axs, Ts): adjust_text(T, ax=ax, expand=(1.15, 1.3), arrowprops=dict(arrowstyle="-", color="#999999", lw=0.4))
fig.legend(handles=[Line2D([], [], marker=FAMM[f], ls="", ms=4, color=FAMC[f], mec="black", mew=0.4, label=f) for f in FAMC], frameon=False, loc="lower center", ncol=6, fontsize=6, bbox_to_anchor=(0.5, -0.1), handletextpad=0.2)
for a, l in zip(axs, "abc"): PL(a, l)
fig.savefig(B + "fig_map24.pdf", bbox_inches="tight"); fig.savefig(B + "fig_map24.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- macros
def f2(x): return f"{x:.2f}".replace("-", "\\ensuremath{-}")
def fp(p): return "{<}0.001" if p < 0.001 else "{=}" + f"{p:.3f}"
mac = {"NCards": "684", "NSettings": "24", "EvOneTF": f"{ev[0]*100:.1f}", "EvTenTF": f"{ev[:10].sum()*100:.0f}", "QninetyfiveTF": f2(pl["q95"]), "RhoPConeATF": f2(pl["rA"][0]),
       "RtwoChemPConeTF": f2(R2.loc["PC1", "concept"]), "RtwoAppPConeTF": f2(R2.loc["PC1", "app"]), "RtwoStylePCthreeTF": f2(R2.loc["PC3", "style"])}
mac["PlanePTF"] = fp(sel("gemini", "controlled", "gemini001").plane_p)
for c, n in {"plane_p": "CntPlane", "maxA_p": "CntMaxA", "maxB_p": "CntMaxB", "locoA_p": "CntProbeRawA", "locoB_p": "CntProbeRawB", "ancA_p": "CntAxisRawA", "ancB_p": "CntAxisRawB",
             "adjA_p": "CntAxisA", "adjB_p": "CntAxisB", "adjA_pw": "CntAxisAw", "adjB_pw": "CntAxisBw", "coreA_p": "CntCoreA", "coreB_p": "CntCoreB", "contA_p": "CntContA", "contB_p": "CntContB"}.items():
    mac[n] = str(int((S[c] < 0.05).sum()))
for c, n in {"rlocoA_p": "CntProbeA", "rlocoB_p": "CntProbeB", "rlocoA_pw": "CntProbeAw", "rlocoB_pw": "CntProbeBw"}.items(): mac[n] = str(int((R[c] < 0.05).sum()))
agree = []
for enc in encs:
    for corp in corps:
        for t in "AB":
            g = pd.Series(EF[f"gemini|{corp}|{enc}|{t}"]); c = pd.Series(EF[f"claude|{corp}|{enc}|{t}"])[g.index]
            agree.append(dict(encoder=enc, corpus=corp, target=t, rho=spearmanr(g, c)[0]))
Ag = pd.DataFrame(agree); Ag.to_csv(B + "results24/generator_agreement24.csv", index=False)
ctl, exp_ = S[S.corpus == "controlled"], S[S.corpus == "explicit"]
for t in "AB":
    mac[f"AgreeMed{t}"] = f2(Ag[Ag.target == t].rho.median()); mac[f"AgreeMin{t}"] = f2(Ag[Ag.target == t].rho.min()); mac[f"AgreeMax{t}"] = f2(Ag[Ag.target == t].rho.max())
    mac[f"MedAxisRaw{t}Controlled"] = f2(ctl[f"anc{t}"].median()); mac[f"MedProbeRaw{t}"] = f2(S[f"loco{t}"].median())
    for corp in corps:
        mac[f"MedAxis{t}{corp.capitalize()}"] = f2(S[S.corpus == corp][f"adj{t}"].median()); mac[f"MedProbe{t}{corp.capitalize()}"] = f2(R[R.corpus == corp][f"rloco{t}"].median())
        for kk, w in [(10, "Ten"), (16, "Sixteen"), (20, "Twenty")]:
            mac[f"Pow{t}{corp.capitalize()}{w}"] = f"{P[(P.target == t) & (P.corpus == corp) & (P.k == kk)].detect.mean()*100:.0f}"
            g2 = P[(P.target == t) & (P.corpus == corp) & (P.encoder == "gemini2") & (P.k == kk)]
            mac[f"PowGtwo{t}{corp.capitalize()}{w}"] = f"{g2.detect.mean()*100:.0f}"
    for kf in ["concept", "app", "duty", "style", "focus"]: mac[f"MedUq{t}{kf.capitalize()}"] = f2(ctl[f"uq{t}_{kf}"].median())
mac["MedUqBConceptExp"] = f2(exp_["uqB_concept"].median()); mac["MedUqBAppExp"] = f2(exp_["uqB_app"].median())
for _, r in NM.iterrows():
    e = {"gemini001": "GA", "gemini2": "GB", "mpnet": "MP", "qwen3_06b": "QW"}[r.encoder]; mac[f"{e}Name{r.target}"] = f2(r.rho); mac[f"{e}Name{r.target}p"] = fp(r.p)
for g in gens:
    for c in corps:
        for e in encs:
            row = sel(g, c, e); key = {"gemini": "Gm", "claude": "Cl"}[g] + {"controlled": "Ctl", "masked": "Msk", "explicit": "Exp"}[c] + {"gemini001": "GA", "gemini2": "GB", "mpnet": "MP", "qwen3_06b": "QW"}[e]
            for col, n in [("adjA", "AxA"), ("adjB", "AxB"), ("rlocoA", "PrA"), ("rlocoB", "PrB"), ("locoB", "PrRawB")]: mac[key + n] = f2(row[col]); mac[key + n + "p"] = fp(row[col + "_p"])
assert all(re.fullmatch(r"[A-Za-z]+", k) for k in mac)
open(B + "results24/results_macros24.tex", "w").write("% Auto-generated by make_outputs24.py from results24/*.csv; do not edit by hand.\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in sorted(mac.items())))

# ---- appendix table
def cellv(r, p, pw):
    s = f"{r:.2f}".replace("-", "$-$"); s = f"\\textbf{{{s}}}" if p < 0.05 else s
    return s + ("$^{\\dagger}$" if pw < 0.05 else "")
GN = {"gemini": "Gemini", "claude": "Claude"}; CN = {"controlled": "controlled", "masked": "masked", "explicit": "stated"}; EN = {"gemini001": "Gemini-001", "gemini2": "Gemini-2", "mpnet": "MPNet", "qwen3_06b": "Qwen3-0.6B"}
L = [r"\begin{tabular}{@{}lllccccc@{}}", r"\toprule", r"Generator & Corpus & Encoder & PCA plane $p$ & \multicolumn{2}{c}{Probe} & \multicolumn{2}{c}{TRIZ axis} \\",
     r"\cmidrule(lr){5-6}\cmidrule(lr){7-8}", r" & & & & $A$ & $B$ & $A$ & $B$ \\", r"\midrule"]
for g in gens:
    for c in corps:
        for i, e in enumerate(encs):
            row = sel(g, c, e); pp = "$<$0.001" if row.plane_p < 0.001 else f"{row.plane_p:.3f}"
            L.append(f"{GN[g] if (c == 'controlled' and i == 0) else ''} & {CN[c] if i == 0 else ''} & {EN[e]} & {pp} & {cellv(row.rlocoA, row.rlocoA_p, row.rlocoA_pw)} & {cellv(row.rlocoB, row.rlocoB_p, row.rlocoB_pw)} & {cellv(row.adjA, row.adjA_p, row.adjA_pw)} & {cellv(row.adjB, row.adjB_p, row.adjB_pw)} \\\\")
        L.append(r"\addlinespace[1pt]")
L[-1] = r"\bottomrule"; L.append(r"\end{tabular}")
open(B + "results24/tab_results24.tex", "w").write("\n".join(L) + "\n")
print("outputs written", len(mac))
