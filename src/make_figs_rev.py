"""Figures of the revised manuscript (v3): PCA structure with unique R^2, result grid, baselines, joint trade-off/controls, subset stability."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
from sklearn.linear_model import LinearRegression
import analysis24 as A24, rev24 as R
from labels24 import LABELS
if "apply_figure_style" in globals(): apply_figure_style(sizes=(8, 7, 6))
else: plt.rcParams.update({"font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 7.5, "legend.fontsize": 6.5})
PL = lambda ax, l, x=-0.16: ax.text(x, 1.06, l, transform=ax.transAxes, fontsize=9, fontweight="bold")
W = 6.3; D = "results_rev/"; OUT = "figures/"
CC = {"controlled": "#0072B2", "masked": "#E69F00", "explicit": "#009E73"}; LBL = {"controlled": "controlled", "masked": "names masked", "explicit": "properties stated"}
def save(fig, name):
    fig.savefig(OUT + name + ".pdf", bbox_inches="tight"); fig.savefig(OUT + name + ".png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- Fig. 2: PCA structure, marginal and unique R^2
df = pd.read_csv("data24/cards24_gemini_controlled.csv"); X = np.load("data24/emb24_gemini001.npz")["gemini_controlled"].astype(float)
Z, ev = A24.pca_scores(X); F = ["concept", "app", "duty", "style", "focus"]
pl = A24.pca_plane_test(Z, df, LABELS, (df["style"] == "S2").astype(int).values, n=2000, rng=np.random.default_rng(3))
def r2(cols, z):
    Dm = pd.get_dummies(df[cols].astype(str), drop_first=True).values.astype(float); return LinearRegression().fit(Dm, z).score(Dm, z)
U = np.array([[r2(F, Z[:, k]) - r2([g for g in F if g != f], Z[:, k]) for k in range(10)] for f in F])
Mg = np.array([[r2([f], Z[:, k]) for k in range(10)] for f in F])
k = np.arange(1, 11)
fig = plt.figure(figsize=(W, 2.6)); gs = fig.add_gridspec(1, 3, width_ratios=[0.65, 1.8, 1.0], wspace=0.6)
a1, a2, a3 = [fig.add_subplot(gs[0, i]) for i in range(3)]
a1.bar(k, ev[:10] * 100, color="#7F7F7F", width=0.7); a1.set_xlabel("Component"); a1.set_ylabel("Explained variance (%)"); a1.set_xticks([1, 5, 10])
a2.imshow(Mg, cmap="Greys", vmin=0, vmax=1, aspect="auto")
for i in range(5):
    for j in range(10):
        a2.text(j, i - 0.17, f"{100*Mg[i,j]:.0f}", ha="center", va="center", fontsize=5.6, color="white" if Mg[i, j] > 0.55 else "black")
        a2.text(j, i + 0.23, f"({100*max(U[i,j],0):.0f})", ha="center", va="center", fontsize=4.8, color="white" if Mg[i, j] > 0.55 else "#444444")
a2.set_xticks(range(10)); a2.set_xticklabels([str(i) for i in k]); a2.set_yticks(range(5)); a2.set_yticklabels(["Chemistry", "Application", "Duty", "Style", "Emphasis"])
a2.set_xlabel(r"Component: $R^2$ (unique $R^2$), %")
for s_ in a2.spines.values(): s_.set_visible(False)
a3.axhspan(0, pl["q95"], color="#BBBBBB", alpha=0.35, lw=0)
a3.plot(k, np.abs(pl["rA"]), "-o", color="#E69F00", ms=3, lw=1.1, label="A"); a3.plot(k, np.abs(pl["rB"]), "-s", color="#0072B2", ms=3, lw=1.1, label="B")
a3.text(0.7, pl["q95"] + 0.015, "95% permutation band", ha="left", va="bottom", fontsize=6, color="#555555")
a3.set_xticks([1, 5, 10]); a3.set_xlabel("Component"); a3.set_ylabel(r"Card-level $|\rho|$"); a3.set_ylim(0, 0.95); a3.set_xlim(0.4, 10.6)
a3.legend(frameon=False, loc="upper right", ncol=2, handlelength=1.5)
for ax, l in zip([a1, a2, a3], "abc"): PL(ax, l, -0.3 if l == "a" else -0.16)
save(fig, "fig_pca_rev")

# ---- Fig. 3: grid (fold-pure probe, adjusted anchored axis)
pr = pd.read_csv(D + "probe_rev.csv"); ax_ = pd.read_csv(D + "axes_rev.csv")
order = [(g, c, e) for g in R.GENS for c in R.CORPORA for e in R.ENCODERS]
def get(dfm, g, c, e, t, **kw):
    d = dfm[(dfm.generator == g) & (dfm.corpus == c) & (dfm.encoder == e) & (dfm.target == t)]
    for kk, v in kw.items(): d = d[d[kk] == v]
    return d.iloc[0]
rows = [("Probe, A", lambda o: get(pr, *o, "A", method="LOCO-adj-w", alpha=1000.0)), ("Probe, B", lambda o: get(pr, *o, "B", method="LOCO-adj-w", alpha=1000.0)),
        ("Axis, A", lambda o: get(ax_, *o, "A", adjusted=True)), ("Axis, B", lambda o: get(ax_, *o, "B", adjusted=True))]
V = np.array([[f(o).rho for o in order] for _, f in rows]); Pv = np.array([[f(o).p for o in order] for _, f in rows]); Pw = np.array([[f(o).p_within for o in order] for _, f in rows])
enc_short = {"gemini001": "G1", "gemini2": "G2", "mpnet": "MP", "qwen3_06b": "QW"}
fig, ax = plt.subplots(figsize=(W, 2.45)); im = ax.imshow(V, cmap="PuOr_r", norm=TwoSlopeNorm(0, -1, 1), aspect="auto")
for i in range(4):
    for j in range(24):
        col = "white" if abs(V[i, j]) > 0.6 else "black"
        ax.text(j, i - 0.13, f"{V[i,j]:.2f}".replace("0.", ".").replace("-.", "\u2212."), ha="center", va="center", fontsize=5.6, color=col, fontweight="bold" if Pv[i, j] < 0.05 else "normal")
        mk = ("*" if Pv[i, j] < 0.05 else "") + ("\u2020" if Pw[i, j] < 0.05 else "")
        if mk: ax.text(j, i + 0.3, mk, ha="center", va="center", fontsize=5.6, color=col)
ax.set_yticks(range(4)); ax.set_yticklabels([r for r, _ in rows]); ax.set_xticks(range(24)); ax.set_xticklabels([enc_short[e] for (_, _, e) in order], fontsize=6)
for x in [3.5, 7.5, 15.5, 19.5]: ax.axvline(x, color="white", lw=1.4)
ax.axvline(11.5, color="black", lw=1.4); ax.axhline(1.5, color="white", lw=1.4)
for k_, (g, c) in enumerate([(g, c) for g in R.GENS for c in R.CORPORA]):
    ax.text(k_ * 4 + 1.5, -0.85, {"controlled": "controlled", "masked": "names masked", "explicit": "stated"}[c], ha="center", va="bottom", fontsize=6.5)
for k_, g in enumerate(R.GENS): ax.text(k_ * 12 + 5.5, -1.5, {"gemini": "Gemini-written cards", "claude": "Claude-written cards"}[g], ha="center", va="bottom", fontsize=7.5)
for s_ in ax.spines.values(): s_.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01); cb.set_label(r"Concept-level $\rho$", fontsize=6.5); cb.ax.tick_params(labelsize=6)
save(fig, "fig_grid_rev")

# ---- Fig. 4: baselines and routes (controlled corpora)
tf = pd.read_csv(D + "tfidf_rev.csv"); va = pd.read_csv(D + "valence_rev.csv"); ct = pd.read_csv(D + "controls_rev.csv")
ctl = lambda d: d[d.corpus == "controlled"]
def bestg(d): return d.loc[d.groupby(["generator", "encoder", "target"]).rho.idxmax()] if "encoder" in d else d.loc[d.groupby(["generator", "target"]).rho.idxmax()]
items = [("Family only", "sup", bestg(ctl(pr[pr.method == "family-only"]))),
         ("Context only", "sup", bestg(ctl(pr[pr.method == "context-only"]))),
         ("Names only", "sup", bestg(ctl(pr[pr.method == "names-only"]))),
         ("TF-IDF", "sup", ctl(tf[(tf.method == "TF-IDF") & (tf.alpha == 1.0)])),
         ("TF-IDF, context removed", "sup", ctl(tf[(tf.method == "TF-IDF-adj") & (tf.alpha == 1.0)])),
         ("Embedding probe", "sup", ctl(pr[(pr.method == "LOCO-w") & (pr.alpha == 1000.0)])),
         ("Embedding probe, context removed", "sup", ctl(pr[(pr.method == "LOCO-adj-w") & (pr.alpha == 1000.0)])),
         ("Same, leave one family out", "sup", ctl(pr[(pr.method == "LOFO-adj-w") & (pr.alpha == 1000.0)])),
         ("TRIZ axis, raw", "free", ctl(ax_[~ax_.adjusted])),
         ("TRIZ axis, context-adjusted", "free", ctl(ax_[ax_.adjusted])),
         ("TRIZ axis, valence removed", "free", ctl(va.rename(columns={"rho_orth": "rho"}))),
         ("Valence control axis", "free", ctl(ct[ct.control == "V"]))]
fig, axs = plt.subplots(1, 2, figsize=(W, 2.7), sharey=True, gridspec_kw=dict(wspace=0.06))
for ax, t, ttl in [(axs[0], "A", "Specific energy (A)"), (axs[1], "B", "Cycle-life robustness (B)")]:
    for i, (nm, kind, d) in enumerate(items):
        v = d[d.target == t].rho.values; y = len(items) - 1 - i; col = "#CC79A7" if kind == "sup" else "#009E73"
        ax.plot([v.min(), v.max()], [y, y], color=col, lw=1.2, alpha=0.6); ax.scatter(v, np.full(len(v), y), s=7, color=col, alpha=0.45, lw=0)
        ax.scatter([np.median(v)], [y], s=26, marker="D", color=col if kind == "sup" else "white", edgecolor=col, lw=1.1, zorder=3)
    ax.axvline(0, color="#999999", lw=0.6, ls=":"); ax.set_xlim(-0.55, 1.0); ax.set_title(ttl, loc="left"); ax.set_xlabel(r"Concept-level Spearman $\rho$ with labels")
    ax.axhline(3.5, color="#DDDDDD", lw=0.6)
axs[0].set_yticks(range(len(items))); axs[0].set_yticklabels([nm for nm, _, _ in items][::-1])
axs[1].legend(handles=[Line2D([], [], marker="D", ls="", color="#CC79A7", label="supervised (held-out chemistry)"),
                       Line2D([], [], marker="D", ls="", mfc="white", color="#009E73", label="label-free axis")], frameon=False, loc="lower center", fontsize=6.5, ncol=2, bbox_to_anchor=(0.3, -0.32))
for a, l in zip(axs, "ab"): PL(a, l, -0.05 if l == "b" else -0.62)
save(fig, "fig_baselines_rev")

# ---- Fig. 5: joint trade-off structure and negative controls
jt = pd.read_csv(D + "joint_rev.csv"); j1 = jt[jt.adjusted].copy(); vA = va[va.target == "A"]
key = lambda d: d.generator + d.corpus + d.encoder
j1["k"] = key(j1); vA = vA.assign(k=key(vA)); m = j1.merge(vA[["k", "rho_effAB_orth", "joint_orth", "rec_tradeoff_orth"]], on="k")
fig, axs = plt.subplots(1, 3, figsize=(W, 2.45), gridspec_kw=dict(wspace=0.62, width_ratios=[1, 1, 1.25]))
from scipy.stats import spearmanr as _sp
lab_rho = _sp(R.YA, R.YB)[0]
for ax, (c0, c1, ttl, yl) in zip(axs[:2], [("rho_effAB", "rho_effAB_orth", "A–B association", r"Spearman $\rho$ of A and B effects"),
                                            ("rec_tradeoff", "rec_tradeoff_orth", "Opposing pairs", "Recall of opposing pairs")]):
    for _, r in m.iterrows():
        ax.plot([0, 1], [r[c0], r[c1]], color=CC[r.corpus], lw=0.6, alpha=0.5); ax.scatter([0, 1], [r[c0], r[c1]], s=8, color=CC[r.corpus], lw=0, alpha=0.8)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["TRIZ axes", "valence\nremoved"]); ax.set_xlim(-0.35, 1.35); ax.set_ylabel(yl); ax.set_title(ttl, loc="left")
axs[0].axhline(lab_rho, color="black", ls="--", lw=0.8); axs[0].text(-0.3, lab_rho + 0.03, "labels", ha="left", va="bottom", fontsize=6)
axs[1].axhline(0.5, color="#999999", ls=":", lw=0.6)
ax = axs[2]; groups = [("A axis", ax_[ax_.adjusted & (ax_.target == "A")].rho), ("Valence", ct[(ct.control == "V") & (ct.target == "A")].rho),
                       ("Formality", ct[(ct.control == "F") & (ct.target == "A")].rho), ("Colour", ct[(ct.control == "K") & (ct.target == "A")].rho),
                       ("B axis", ax_[ax_.adjusted & (ax_.target == "B")].rho), ("Valence", ct[(ct.control == "V") & (ct.target == "B")].rho),
                       ("Formality", ct[(ct.control == "F") & (ct.target == "B")].rho), ("Colour", ct[(ct.control == "K") & (ct.target == "B")].rho)]
pos = [0, 1, 2, 3, 4.8, 5.8, 6.8, 7.8]
bp = ax.boxplot([g.values for _, g in groups], positions=pos, widths=0.6, patch_artist=True, showfliers=False, medianprops=dict(color="black", lw=1))
for i, b in enumerate(bp["boxes"]): b.set_facecolor(("#E69F00" if i < 4 else "#0072B2") if i in (0, 4) else "#DDDDDD"); b.set_lw(0.6)
ax.set_xticks(pos); ax.set_xticklabels([n for n, _ in groups], rotation=60, ha="right", fontsize=6); ax.axhline(0, color="#999999", lw=0.6, ls=":")
ax.text(1.5, 0.95, "vs label A", ha="center", fontsize=6.5); ax.text(6.3, 0.95, "vs label B", ha="center", fontsize=6.5); ax.set_ylim(-0.6, 1.05)
ax.set_ylabel(r"Concept-level $\rho$"); ax.set_title("Control axes", loc="left")
fig.legend(handles=[Line2D([], [], marker="o", ls="-", lw=0.6, ms=3, color=CC[c], label=LBL[c]) for c in CC], frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.36, -0.12), fontsize=6.5)
for a, l in zip(axs, "abc"): PL(a, l, -0.3)
save(fig, "fig_joint_rev")

# ---- Fig. 6: subset detection stability with refitted adjustment
sr = pd.read_csv(D + "subset_refit_rev.csv")
full = ax_[ax_.adjusted].assign(k=24, detect=lambda d: (d.p < 0.05).astype(float))[["generator", "corpus", "encoder", "target", "k", "detect"]]
sr = pd.concat([sr, full], ignore_index=True)
fig, axs = plt.subplots(1, 2, figsize=(W, 2.3), sharey=True, gridspec_kw=dict(wspace=0.08))
for ax, t, ttl in [(axs[0], "A", "Specific energy (A)"), (axs[1], "B", "Cycle-life robustness (B)")]:
    for corp in R.CORPORA:
        sub = sr[(sr.target == t) & (sr.corpus == corp)]
        for _, d in sub.groupby(["generator", "encoder"]): ax.plot(d.k, d.detect, color=CC[corp], lw=0.5, alpha=0.3)
        mm = sub.groupby("k").detect.mean(); ax.plot(mm.index, mm.values, "-o", color=CC[corp], ms=3, lw=1.6, label=LBL[corp])
    ax.set_xticks([6, 8, 10, 12, 16, 20, 24]); ax.set_xlabel("Number of chemistries in the subset"); ax.set_title(ttl, loc="left"); ax.set_ylim(-0.03, 1.03)
axs[0].set_ylabel("Share of subsets with p < 0.05"); axs[1].legend(frameon=False, loc="upper left", fontsize=6.5)
for a, l in zip(axs, "ab"): PL(a, l)
save(fig, "fig_subset_rev")
print("figures written")
