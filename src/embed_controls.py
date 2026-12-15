"""Embed the negative-control pole sentences with the four encoders -> data24/emb24ctl_<enc>.npz."""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import numpy as np
import embed24 as E
from control_anchors import CONTROLS
for name in _s.argv[1:]:
    fn = getattr(E, name); out = {}
    for ax, d in CONTROLS.items():
        for pole in ("high", "low"):
            out[f"{ax}_{pole}"] = np.asarray(fn(d[pole]), dtype=np.float32)
    np.savez(f"data24/emb24ctl_{name}.npz", **out); print(name, {k: v.shape for k, v in out.items()}["V_high"])
