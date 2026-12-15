"""Anchored-axis analyses for the revision: exact p-values, shared-permutation maxT, family-centred statistics,
label scenarios and concept subsets, negative-control axes, anchor leave-one-pair-out, joint trade-off preservation,
within-application matched contexts. Writes results_rev/*.csv and results_rev/effects_rev.json."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import json, itertools, numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
import rev24 as R
from control_anchors import CONTROLS
P = np.array(list(itertools.combinations(range(R.NC), 2))); PI, PJ = P[:, 0], P[:, 1]
SAMEF = np.array([R.FAMILY[R.CONCEPTS[i]] == R.FAMILY[R.CONCEPTS[j]] for i, j in P])

def wf_conc_null(m, y, perms):
    """Within-family pairwise concordance for observed labels and for each permuted label vector (vectorised)."""
    dm = (m[PI] - m[PJ])[SAMEF]
    def conc(Yp):
        dy = (Yp[:, PI] - Yp[:, PJ])[:, SAMEF]; s = np.sign(dy * dm); valid = dy != 0
        return ((s > 0) + 0.5 * ((s == 0) & valid)).sum(1) / valid.sum(1)
    return conc(y[None, :])[0], conc(y[perms])

def joint_vec(eA, eB, YA, YB, w=None):
    """Joint sign agreement over label-untied pairs, vectorised over rows of YA/YB (n x 24)."""
    sAe = np.sign(eA[PI] - eA[PJ]); sBe = np.sign(eB[PI] - eB[PJ])
    sAy = np.sign(YA[:, PI] - YA[:, PJ]); sBy = np.sign(YB[:, PI] - YB[:, PJ]); ok = (sAy != 0) & (sBy != 0)
    W = ok * (1 if w is None else w[PI] * w[PJ])
    return (W * ((sAy == sAe) & (sBy == sBe))).sum(1) / W.sum(1)

def unit(v): return v / np.linalg.norm(v)
def direction(hi, lo):
    hi = hi / np.linalg.norm(hi, axis=1, keepdims=True); lo = lo / np.linalg.norm(lo, axis=1, keepdims=True); return unit(hi.mean(0) - lo.mean(0))

ax_rows, scen_rows, ctl_rows, lopo_rows, joint_rows, app_rows, cos_rows = [], [], [], [], [], [], []
EFF, NULL, NULLW = {}, {}, {}
rng = np.random.default_rng(31)
for gen in R.GENS:
    for corp in R.CORPORA:
        for enc in R.ENCODERS:
            df, X = R.load(gen, corp, enc); E = np.load(f"data24/emb24_{enc}.npz"); C = np.load(f"data24/emb24ctl_{enc}.npz")
            key = f"{gen}|{corp}|{enc}"; st = dict(generator=gen, corpus=corp, encoder=enc)
            dirs = {t: direction(E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float)) for t in "AB"}
            dirs.update({t: direction(C[f"{t}_high"].astype(float), C[f"{t}_low"].astype(float)) for t in "VFK"})
            if corp == "controlled" and gen == "gemini":
                for a, b in itertools.combinations("ABVFK", 2): cos_rows.append(dict(encoder=enc, pair=a + "-" + b, cos=float(dirs[a] @ dirs[b])))
            eff = {}
            for t in "AB":
                s = R.axis_scores(X, E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
                for adj in (False, True):
                    m = R.effects(s, df, adj).reindex(R.CONCEPTS).values; eff[(t, adj)] = m
                    r, nul, nw = R.rho_perm(m, R.Y[t]); wc, wcn = wf_conc_null(m, R.Y[t], R.PERM_W)
                    fam = {}
                    for f in ("lithium", "aqueous", "sodium"):
                        idx = [R.CI[c] for c in R.CONCEPTS if R.FAMILY[c] == f]
                        if np.std(R.Y[t][idx]) > 0: fam[f] = spearmanr(m[idx], R.Y[t][idx])[0]
                    ax_rows.append(dict(**st, target=t, adjusted=adj, rho=r, conc=R.concordance(m, R.Y[t]),
                        p=(1 + (nul >= r - 1e-12).sum()) / (R.NP + 1), p_within=(1 + (nw >= r - 1e-12).sum()) / (R.NP + 1),
                        wf_conc=wc, wf_p=(1 + (wcn >= wc - 1e-12).sum()) / (R.NP + 1), **{f"rho_{f}": v for f, v in fam.items()}))
                    NULL[(key, t, adj)] = nul; NULLW[(key, t, adj)] = nw
                    if adj: EFF[f"{key}|{t}"] = dict(zip(R.CONCEPTS, m.tolist()))
                # leave-one-pair-out and single-pair axes (adjusted)
                hi, lo = E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float)
                for k in range(6):
                    keep = [i for i in range(6) if i != k]
                    m1 = R.effects(R.axis_scores(X, hi[keep], lo[keep]), df).reindex(R.CONCEPTS).values
                    m2 = R.effects(R.axis_scores(X, hi[[k]], lo[[k]]), df).reindex(R.CONCEPTS).values
                    lopo_rows.append(dict(**st, target=t, pair=k + 1, rho_drop=spearmanr(m1, R.Y[t])[0], rho_single=spearmanr(m2, R.Y[t])[0]))
                # label scenarios, concept subsets, alternative family partition
                m = eff[(t, True)]
                for sc, lab in R.SCEN.items():
                    y = np.array([lab[c][0 if t == "A" else 1] for c in R.CONCEPTS], float); r, nul, nw = R.rho_perm(m, y)
                    scen_rows.append(dict(**st, target=t, scenario=sc, n=24, rho=r, p=(1 + (nul >= r - 1e-12).sum()) / (R.NP + 1),
                                          p_within=(1 + (nw >= r - 1e-12).sum()) / (R.NP + 1)))
                y = R.Y[t]; pa = np.array([A0p for A0p in [R.A0.restricted_perm(R.CONCEPTS, R.ALT_FAMILY, rng) for _ in range(2000)]])
                r = spearmanr(m, y)[0]; nw = R.spearman_rows(np.tile(m, (2000, 1)), rankdata(y)[pa])
                scen_rows.append(dict(**st, target=t, scenario="alternative families", n=24, rho=r, p=np.nan, p_within=(1 + (nw >= r - 1e-12).sum()) / 2001))
                for nm, sub in (("excluding low-confidence", [c for c in R.CONCEPTS if c not in R.LOW_CONFIDENCE]),
                                ("measured commercial only", R.MEASURED), ("excluding overlapping categories", [c for c in R.CONCEPTS if c not in R.OVERLAP])):
                    idx = [R.CI[c] for c in sub]; ys, ms = y[idx], m[idx]; r = spearmanr(ms, ys)[0]
                    pp = np.array([rng.permutation(len(idx)) for _ in range(5000)]); nul = R.spearman_rows(np.tile(ms, (5000, 1)), rankdata(ys)[pp])
                    sub_fam = {c: R.FAMILY[c] for c in sub}; pw = np.array([R.A0.restricted_perm(sub, sub_fam, rng) for _ in range(5000)])
                    nw = R.spearman_rows(np.tile(ms, (5000, 1)), rankdata(ys)[pw])
                    scen_rows.append(dict(**st, target=t, scenario=nm, n=len(idx), rho=r, p=(1 + (nul >= r - 1e-12).sum()) / 5001,
                                          p_within=(1 + (nw >= r - 1e-12).sum()) / 5001))
            # negative-control axes (adjusted effects) against both labels
            for ca in "VFK":
                s = R.axis_scores(X, C[f"{ca}_high"].astype(float), C[f"{ca}_low"].astype(float)); m = R.effects(s, df).reindex(R.CONCEPTS).values
                for t in "AB":
                    r, nul, nw = R.rho_perm(m, R.Y[t])
                    ctl_rows.append(dict(**st, control=ca, target=t, rho=r, p=(1 + (nul >= r - 1e-12).sum()) / (R.NP + 1),
                                         p_within=(1 + (nw >= r - 1e-12).sum()) / (R.NP + 1),
                                         rho_with_axis=spearmanr(m, eff[(t, True)])[0]))
            # joint trade-off preservation (adjusted and raw)
            for adj in (True, False):
                eA, eB = eff[("A", adj)], eff[("B", adj)]
                obs = R.joint_stats(eA, eB, R.YA, R.YB)
                nul = joint_vec(eA, eB, R.YA[R.PERM], R.YB[R.PERM])
                bs = []
                for _ in range(1000):
                    w = np.bincount(rng.integers(0, 24, 24), minlength=24).astype(float); bs.append(joint_vec(eA, eB, R.YA[None], R.YB[None], w)[0])
                pf_lab = R.pareto(R.YA, R.YB); pf_e = R.pareto(eA, eB)
                core = [R.CI[c] for c in R.CONCEPTS if c not in R.LOW_CONFIDENCE]
                pf_lab_c = {core[i] for i in R.pareto(R.YA[core], R.YB[core])}; pf_e_c = {core[i] for i in R.pareto(eA[core], eB[core])}
                repA = np.array([np.log(R.REP[c][0]) for c in R.CONCEPTS]); repB = np.array([np.log(R.REP[c][1]) for c in R.CONCEPTS])
                joint_rows.append(dict(**st, adjusted=adj, joint=obs["joint"], p=(1 + (nul >= obs["joint"] - 1e-12).sum()) / (R.NP + 1),
                    null_mean=nul.mean(), ci_lo=np.quantile(bs, .025), ci_hi=np.quantile(bs, .975), class_agree=obs["class_agree"],
                    prec_tradeoff=obs["prec_trade-off"], rec_tradeoff=obs["rec_trade-off"], prec_dom=obs["prec_dominance"], rec_dom=obs["rec_dominance"],
                    n_pairs=obs["n_pairs"], n_tradeoff=obs["n_trade-off"], n_dom=obs["n_dominance"], **obs["confusion"],
                    joint_cont=R.joint_stats(eA, eB, repA, repB)["joint"], rho_effAB=spearmanr(eA, eB)[0],
                    pareto_lab="+".join(R.CONCEPTS[i] for i in sorted(pf_lab)), pareto_eff="+".join(R.CONCEPTS[i] for i in sorted(pf_e)),
                    pareto_jacc=len(pf_lab & pf_e) / len(pf_lab | pf_e), pareto_core_jacc=len(pf_lab_c & pf_e_c) / len(pf_lab_c | pf_e_c)))
            # matched contexts: within-application concept effects (adjusted for duty, style, focus)
            for t in "AB":
                s = R.axis_scores(X, E[f"{t}_high"].astype(float), E[f"{t}_low"].astype(float))
                for app in ["CE", "EV", "GRID", "UPS", "TOOLS"]:
                    mk = (df.app == app).values; sub = df[mk]
                    m = R.A0.concept_effects(s[mk], sub, ["duty", "style", "focus"]); y = np.array([R.LABELS[c][0 if t == "A" else 1] for c in m.index])
                    if np.std(y) == 0: continue
                    app_rows.append(dict(**st, target=t, app=app, n=len(m), rho=spearmanr(m.values, y)[0]))
            print(key, flush=True)
    pd.DataFrame(ax_rows).to_csv("results_rev/axes_rev.csv", index=False)
# shared-permutation maxT and omnibus (adjusted, full and within-family nulls)
ax = pd.DataFrame(ax_rows); mt = []
for t in "AB":
    for scope, keys in (("primary (controlled)", [k for k in {k[0] for k in NULL} if "|controlled|" in k]), ("all 24", sorted({k[0] for k in NULL}))):
        keys = sorted(keys)
        for nm, NN in (("full", NULL), ("within", NULLW)):
            N = np.vstack([NN[(k, t, True)] for k in keys]); mx = N.max(0)
            look = {f"{r['generator']}|{r['corpus']}|{r['encoder']}": r["rho"] for r in ax_rows if r["target"] == t and r["adjusted"]}
            obs = np.array([look[k] for k in keys])
            om = (1 + (N.mean(0) >= obs.mean() - 1e-12).sum()) / (R.NP + 1)
            for k, o in zip(keys, obs):
                mt.append(dict(target=t, scope=scope, null=nm, setting=k, rho=o, p_maxT=(1 + (mx >= o - 1e-12).sum()) / (R.NP + 1), omnibus_mean=obs.mean(), p_omnibus=om))
for nm, rows in (("axes_rev", ax_rows), ("scenarios_rev", scen_rows), ("controls_rev", ctl_rows), ("anchor_lopo_rev", lopo_rows),
                 ("joint_rev", joint_rows), ("within_app_rev", app_rows), ("cosines_rev", cos_rows), ("maxT_rev", mt)):
    pd.DataFrame(rows).to_csv(f"results_rev/{nm}.csv", index=False)
json.dump(EFF, open("results_rev/effects_rev.json", "w"), indent=1)
print("done")
