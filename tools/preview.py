"""Draw the assemblies from the exported STL files (matplotlib). Writes PNGs to docs/figures."""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cad"))
import build as B

ROOT = B.ROOT
cad = json.load(open(os.path.join(ROOT, "out", "cad.json")))

def load(model, part):
    raw = np.frombuffer(open(os.path.join(ROOT, "cad", "exports", model, part + ".stl"), "rb").read()[84:],
                        dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return raw["v"].astype(float)

def draw(ax, model, stowed=False, elev=22, azim=-58, skip=()):
    man = cad[model]
    light = np.array([0.4, 0.5, 0.75]); light /= np.linalg.norm(light)
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for i in man["instances"]:
        if i["part"] in skip: continue
        M = np.array(i["M"]).reshape(4, 4)
        if stowed:
            H = np.eye(4)
            for h in man["groups"].get(i["group"] or "", []): H = H @ B.hinge(h)
            M = H @ M
        t = load(model, i["part"])
        v = (M @ np.c_[t.reshape(-1, 3), np.ones(len(t) * 3)].T).T[:, :3].reshape(-1, 3, 3)
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.55 + 0.45 * np.clip(n @ light, 0, 1)
        c = np.array(matplotlib.colors.to_rgb(man["colors"][i["color"]]))
        ax.add_collection3d(Poly3DCollection(v, facecolors=np.clip(shade[:, None] * c[None, :], 0, 1), linewidths=0))
        lo, hi = np.minimum(lo, v.reshape(-1, 3).min(0)), np.maximum(hi, v.reshape(-1, 3).max(0))
    mid, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(mid[0] - r, mid[0] + r); ax.set_ylim(mid[1] - r, mid[1] + r); ax.set_zlim(mid[2] - r, mid[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()

os.makedirs(os.path.join(ROOT, "docs", "figures"), exist_ok=True)
jobs = [("pathfinder_deployed", "pathfinder", False, 24, -128, ()), ("pathfinder_stowed", "pathfinder", True, 24, -128, ("uhf_antenna",)),
        ("pathfinder_back", "pathfinder", False, 18, 145, ()), ("reference", "reference", False, 24, -60, ())]
for name, model, stowed, el, az, skip in jobs:
    fig = plt.figure(figsize=(7, 7), dpi=110); ax = fig.add_subplot(111, projection="3d")
    draw(ax, model, stowed, el, az, skip)
    fig.subplots_adjust(0, 0, 1, 1); fig.savefig(os.path.join(ROOT, "docs", "figures", name + ".png"), transparent=False, facecolor="white"); plt.close(fig)
print("wrote", [j[0] for j in jobs])
