"""Build the CAD: write params.scad from the model, render every part to STL,
write the assembly files, and check masses and the stowed envelope.

Needs out/model.json (run sim/run_all.py first) and `npm install` in this folder.
"""
import json
import math
import os
import re
import struct
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = json.load(open(os.path.join(ROOT, "out", "model.json")))
P = MODEL["params"]

COLORS = {"alu": "#a9b1bb", "rail": "#59626e", "radiator": "#cfe1f7", "solar": "#e08a2c", "compute": "#1f9e8a",
          "board": "#56617a", "mech": "#3f4650", "battery": "#c9a63c", "white": "#f4f6f8", "bus": "#8d96a3"}
DENSITY = {"rail": 2.81, "end_frame": 2.81, "side_panel": 2.70, "sun_panel": 2.70, "closeout": 2.70, "shelf": 2.70,
           "fin_plate": 2.70, "lid": 2.70, "hinge_base": 2.81, "hinge_leaf": 2.81, "tie_cleat": 2.70, "cutter": 2.70}


# ------------------------------------------------------------ transforms
def rot(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y, z = a
    R = np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                  [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                  [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
    M = np.eye(4)
    M[:3, :3] = R
    return M


def trans(t):
    M = np.eye(4)
    M[:3, 3] = t
    return M


def place(t, r=(0, 0, 0)):
    """Same convention as OpenSCAD: translate(t) rotate([rx, ry, rz])."""
    return trans(t) @ rot((0, 0, 1), r[2]) @ rot((0, 1, 0), r[1]) @ rot((1, 0, 0), r[0])


def hinge(h):
    return trans(h["p"]) @ rot(h["axis"], h["deg"]) @ trans([-v for v in h["p"]])


# ------------------------------------------------------------- manifests
def pathfinder():
    F = P["pf"]
    s1, s2 = F["module_centres_z_mm"]
    hx = F["body_mm"][0] / 2
    groups = {
        "fin": [{"p": [0, -110.65, -214], "axis": [1, 0, 0], "deg": -90}],
        "wingR1": [{"p": [116.4, 114.15, 0], "axis": [0, 0, 1], "deg": -90}],
        "wingL1": [{"p": [-116.4, 114.15, 0], "axis": [0, 0, 1], "deg": 90}],
    }
    pw = F["panel_mm"][0]
    h2 = 126.05 + pw + 1.5                      # fold line between inner and outer panel
    groups["wingR2"] = groups["wingR1"] + [{"p": [h2, 113.9, 0], "axis": [0, 0, 1], "deg": 180}]
    groups["wingL2"] = groups["wingL1"] + [{"p": [-h2, 113.9, 0], "axis": [0, 0, 1], "deg": 180}]
    I = []

    def add(part, t, r=(0, 0, 0), color="alu", group=None, explode=(0, 0, 0), bom=None, label=None):
        I.append({"part": part, "t": list(t), "r": list(r), "color": color, "group": group,
                  "explode": list(explode), "bom": bom, "label": label})

    for (sx, sy, rz) in ((-1, -1, 0), (1, -1, 90), (1, 1, 180), (-1, 1, 270)):
        add("rail", (sx * hx, sy * hx, -227), (0, 0, rz), "rail", None, (sx * 45, sy * 45, 0), "S-01", "Corner rail")
    add("end_frame", (0, 0, -227), color="alu", explode=(0, 0, -110), bom="S-02", label="End frame")
    add("end_frame", (0, 0, 221), color="alu", explode=(0, 0, 110), bom="S-02", label="End frame")
    add("side_panel", (109.65, -104.5, -219), (90, 0, 90), explode=(130, 0, 0), bom="S-03", label="Side shear panel")
    add("side_panel", (-109.65, 104.5, -219), (90, 0, -90), explode=(-130, 0, 0), bom="S-03", label="Side shear panel")
    add("sun_panel", (104.5, 109.65, -219), (90, 0, 180), explode=(0, 45, 0), bom="S-04", label="Sun-side panel")
    add("closeout", (103.5, -77, -218), (90, 0, 180), "white", None, (0, -30, 0), "S-05", "Closeout panel")
    for z in (-120, 0, 120):
        add("shelf", (0, 16, z), bom="S-06", label="Avionics shelf")
    # payload fin (moves on the fin hinge)
    fe = (0, -70, -60)
    add("fin_plate", (104.5, -113.65, -215.5), (0, 0, 180), "radiator", "fin", fe, "F-01", "Fin plate (the radiator)")
    for s in (s1, s2):
        y = -113.65 - s
        add("jetson", (0, y, -212.5), color="compute", group="fin", explode=(0, -70, -20), bom="F-02", label="Compute module")
        add("carrier", (0, y, -194.5), color="board", group="fin", explode=(0, -70, 25), bom="F-03", label="Carrier board")
        add("lid", (0, y, -212.5), color="radiator", group="fin", explode=(0, -70, 75), bom="F-04", label="Module lid")
    for sx in (-1, 1):
        add("hinge_base", (sx * 70, -110.65, -214), color="mech", explode=(0, 0, -110), bom="F-06", label="Fin hinge, bus side")
        add("hinge_leaf", (sx * 70, -110.65, -214), color="mech", group="fin", explode=fe, bom="F-06", label="Fin hinge, fin side")
        for s in (215, 420):
            add("tie_cleat", (sx * 98, -113.65 - s, -212.5), color="mech", group="fin", explode=fe, bom="F-07", label="Tie cleat")
        add("cutter", (sx * 80, -100, 205), color="mech", bom="F-07", label="Cord cutter, fin")
        add("coupon", (sx * 40, -113.65 - 405, -219.5), (180, 0, 0), "white" if sx < 0 else "mech", "fin", (0, -70, -95), "F-11", "Coating coupon")
        add("cutter", (sx * 99.5, 0, 40), (0, sx * 90, 0), "mech", None, (0, 0, 0), "P-04", "Cord cutter, wing")
    add("coupon", (80, 117.45, 213), (-90, 0, 0), "white", None, (0, 95, 0), "F-11", "Coating coupon, Sun-facing")
    # solar array
    add("solar_panel", (-pw / 2, 111.15, 219), (-90, 0, 0), "solar", None, (0, 95, 0), "P-02", "Body solar panel")
    for sx, g1, g2 in ((1, "wingR1", "wingR2"), (-1, "wingL1", "wingL2")):
        x1 = 126.05 if sx > 0 else -126.05 - pw
        x2 = 126.05 + pw + 3 if sx > 0 else -126.05 - 2 * pw - 3
        add("solar_panel", (x1, 111.15, 219), (-90, 0, 0), "solar", g1, (sx * 60, 0, 0), "P-01", "Solar panel, inner")
        add("solar_panel", (x2, 111.15, 219), (-90, 0, 0), "solar", g2, (sx * 130, 0, 0), "P-01", "Solar panel, outer")
        for z in (-159, 159):
            add("panel_hinge", (sx * 116.4, 114.15, z), (0, 0 if sx > 0 else 180, 0), "mech", g1, (sx * 60, 0, 0), "P-03", "Panel hinge")
            add("panel_hinge", (sx * h2, 113.9, z), (0, 180 if sx > 0 else 0, 0), "mech", g1, (sx * 60, 0, 0), "P-03", "Panel hinge")
    # bought units inside the bus
    add("battery", (0, 15, -211), color="battery", bom="P-06", label="Battery pack")
    add("eps", (0, 15, -143), color="board", bom="P-05", label="Power conditioning unit")
    add("obc", (-45, 15, -112), color="board", bom="A-01", label="Flight computer")
    add("uhf_radio", (-45, 15, -95), color="board", bom="R-01", label="UHF transceiver")
    add("sband_tx", (-45, 15, -75), color="board", bom="R-03", label="S-band transmitter")
    add("wheel", (-50, 0, 5), color="mech", bom="C-01", label="Reaction wheel")
    add("wheel", (40, 60, 35), (0, 90, 0), "mech", bom="C-01", label="Reaction wheel")
    add("wheel", (-60, -60, 35), (-90, 0, 0), "mech", bom="C-01", label="Reaction wheel")
    add("wheel", (-55, 55, 34), (35, 0, 45), "mech", bom="C-01", label="Reaction wheel (spare axis)")
    add("torquer", (-45, -68, 10), (0, 90, 0), "board", bom="C-03", label="Magnetorquer")
    add("torquer", (-90, -30, 10), (-90, 0, 0), "board", bom="C-03", label="Magnetorquer")
    add("torquer", (90, 70, 5), color="board", bom="C-03", label="Magnetorquer")
    add("star_tracker", (12, -45, 60), (0, 90, 0), "mech", bom="C-02", label="Star tracker")
    add("gnss", (103, 45, 150), (0, 90, 0), "board", bom="A-02", label="Navigation antenna")
    add("sband_patch", (-104, 45, 150), (0, -90, 0), "white", bom="R-04", label="S-band patch antenna")
    add("uhf_antenna", (0, 0, 221), color="mech", explode=(0, 0, 150), bom="R-02", label="UHF antenna")
    return {"name": "pathfinder", "unit": "mm", "instances": I, "groups": groups}


def reference():
    r = MODEL["ref"]
    I = []

    def add(part, t, r_=(0, 0, 0), color="bus", explode=(0, 0, 0), stow=None, label=None):
        I.append({"part": part, "t": list(t), "r": list(r_), "color": color, "group": None, "explode": list(explode),
                  "stow": stow, "bom": None, "label": label})

    add("bus", (0, 0, 0), label="Bus: structure, pumps, power electronics, avionics")
    add("computer", (0, -0.1, 0), color="compute", explode=(0, -7, 0), label="Computer: 187 kW, liquid cooled")
    for sx in (1, -1):
        ry = 0 if sx > 0 else 180
        add("array_wing", (sx * 3.0, 1.5, 0), (0, ry, 0), "solar", (sx * 6, 0, 0),
            {"origin": [sx * 3.0, 1.5, 0], "axis": [1, 0, 0], "min": 0.04}, "Solar wing: %.1f m x %.0f m" % (r["array"]["wing_len"], r["array"]["height"]))
        add("array_yoke", (sx * 1.5, 1.45, 0), (0, ry, 0), "mech", (sx * 3, 0, 0), None, "Yoke")
    for sz in (1, -1):
        rx = 0 if sz > 0 else 180
        add("radiator_wing", (0, -2.0, sz * 1.5), (rx, 0, 0), "radiator", (0, 0, sz * 6),
            {"origin": [0, -2.0, sz * 1.5], "axis": [0, 0, 1], "min": 0.04}, "Radiator wing: %.1f m x %.0f m, both faces radiate" % (r["radiator"]["wing_len"], r["radiator"]["width"]))
        for sx in (-1, 1):
            add("thruster", (sx * 1.0, 0.8, sz * 1.5), (rx, 0, 0), "mech", (0, 0, sz * 2), None, "Electric thruster")
    for sx in (-1, 1):
        for sz in (-1, 1):
            add("laser_terminal", (sx * 1.1, -1.5, sz * 1.1), (90, 0, 0), "white", (0, -2.5, 0), None, "Laser link terminal")
    add("antenna", (-1.53, -0.5, 0), (0, -90, 0), "white", (-2.5, 0, 0), None, "Phased-array antenna")
    return {"name": "reference", "unit": "m", "instances": I, "groups": {}}


# ---------------------------------------------------------------- meshes
def read_ascii_stl(path):
    txt = open(path).read()
    v = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", txt), dtype=np.float64)
    return v.reshape(-1, 3, 3)


def write_binary_stl(path, tris):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.where(ln > 0, n / np.maximum(ln, 1e-30), 0)
    with open(path, "wb") as f:
        f.write(b"Cold Sky CAD export".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["n"], rec["v"] = n, tris
        f.write(rec.tobytes())


def volume(tris):
    return float(abs(np.sum(np.einsum("ij,ij->i", tris[:, 0], np.cross(tris[:, 1], tris[:, 2]))) / 6))


def write_params_scad():
    F = P["pf"]
    with open(os.path.join(HERE, "pathfinder", "params.scad"), "w") as f:
        f.write("// Generated by cad/build.py from design/params.json. Do not edit.\n")
        f.write("BX = %g; BY = %g; BZ = %g; RAIL = %g;\n" % (*F["body_mm"], F["rail_mm"]))
        f.write("PW = %g; PL = %g;\n" % tuple(F["panel_mm"]))
        f.write("FW = %g; FL = %g; FT = %g;\n" % tuple(F["fin_mm"]))
        f.write("MOD_S = [%g, %g]; TIE_S = [215, 420];\n" % tuple(F["module_centres_z_mm"]))
    r = MODEL["ref"]
    with open(os.path.join(HERE, "reference", "params.scad"), "w") as f:
        f.write("// Generated by cad/build.py from out/model.json. Do not edit.\n")
        f.write("BUS = %g; ARRAY_LEN = %g; ARRAY_H = %g;\n" % (P["ref"]["bus_m"], r["array"]["wing_len"], r["array"]["height"]))
        f.write("RAD_LEN = %g; RAD_W = %g; RAD_T = %g;\n" % (r["radiator"]["wing_len"], r["radiator"]["width"], P["ref"]["edge_thickness_m"]))


def write_assembly(man, state):
    lines = ["// Generated by cad/build.py. %s, %s." % (man["name"], state), "use <parts.scad>", ""]
    for i in man["instances"]:
        M = i["M_stowed"] if state == "stowed" else i["M"]
        rows = ", ".join("[" + ", ".join("%.6g" % v for v in M[k]) + "]" for k in range(4))
        lines.append('color("%s") multmatrix([%s]) part("%s");' % (COLORS[i["color"]], rows, i["part"]))
    with open(os.path.join(HERE, man["name"], "assembly_%s.scad" % state), "w") as f:
        f.write("\n".join(lines) + "\n")


def build(man, render=True):
    name = man["name"]
    exp = os.path.join(HERE, "exports", name)
    os.makedirs(exp, exist_ok=True)
    parts = sorted({i["part"] for i in man["instances"]})
    stats, meshes = {}, {}
    for p in parts:
        out = os.path.join(exp, p + ".stl")
        if render:
            tmp = out + ".ascii"
            subprocess.run(["node", os.path.join(HERE, "render.mjs"), os.path.join(HERE, name), p, tmp], check=True, cwd=HERE)
            tris = read_ascii_stl(tmp)
            os.remove(tmp)
            write_binary_stl(out, tris)
        else:
            raw = np.frombuffer(open(out, "rb").read()[84:], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            tris = raw["v"].astype(np.float64)
        meshes[p] = tris
        vol = volume(tris)
        lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
        stats[p] = {"triangles": len(tris), "volume": vol, "bbox": [lo.round(3).tolist(), hi.round(3).tolist()],
                    "bytes": os.path.getsize(out)}
        if name == "pathfinder" and p in DENSITY:
            stats[p]["mass_g"] = round(vol / 1000 * DENSITY[p], 1)
    lo_s, hi_s, lo_d, hi_d = [np.full(3, v) for v in (1e9, -1e9, 1e9, -1e9)]
    for i in man["instances"]:
        M = place(i["t"], i["r"])
        H = np.eye(4)
        for h in man["groups"].get(i["group"], []):
            H = H @ hinge(h)
        i["M"], i["M_stowed"] = M, H @ M
        v = np.c_[meshes[i["part"]].reshape(-1, 3), np.ones(len(meshes[i["part"]]) * 3)]
        if i["part"] != "uhf_antenna":       # antenna tapes are drawn deployed
            vs = (i["M_stowed"] @ v.T).T[:, :3]
            lo_s, hi_s = np.minimum(lo_s, vs.min(0)), np.maximum(hi_s, vs.max(0))
        vd = (M @ v.T).T[:, :3]
        lo_d, hi_d = np.minimum(lo_d, vd.min(0)), np.maximum(hi_d, vd.max(0))
    write_assembly(man, "deployed")
    if man["groups"]:
        write_assembly(man, "stowed")
    for i in man["instances"]:
        i["M"] = [round(float(x), 6) for x in i["M"].flatten()]
        del i["M_stowed"]
    man["parts"] = stats
    man["colors"] = COLORS
    man["bbox_stowed"] = [lo_s.round(2).tolist(), hi_s.round(2).tolist()]
    man["bbox_deployed"] = [lo_d.round(2).tolist(), hi_d.round(2).tolist()]
    return man


if __name__ == "__main__":
    render = "--no-render" not in sys.argv
    write_params_scad()
    out = {}
    for man in (pathfinder(), reference()):
        out[man["name"]] = build(man, render)
        m = out[man["name"]]
        print(man["name"], len(m["instances"]), "instances,", len(m["parts"]), "parts,",
              sum(p["triangles"] for p in m["parts"].values()), "triangles,", sum(p["bytes"] for p in m["parts"].values()) // 1024, "KB")
        print("  stowed box", m["bbox_stowed"], "\n  deployed box", m["bbox_deployed"])
    pf = out["pathfinder"]
    rail_plane = P["pf"]["body_mm"][0] / 2
    lo, hi = pf["bbox_stowed"]
    pf["envelope"] = {"protrusion_x": round(max(-lo[0], hi[0]) - rail_plane, 2), "protrusion_y": round(max(-lo[1], hi[1]) - rail_plane, 2),
                      "length_z": round(hi[2] - lo[2], 2), "limit": 6.5}
    print("  envelope", pf["envelope"])
    bom = {b["cad"]: b for b in MODEL["pf"]["bom"] if b["cad"]}
    for p, s in pf["parts"].items():
        if "mass_g" in s:
            print("  %-12s CAD %7.1f g   parts list %s" % (p, s["mass_g"], bom.get(p, {}).get("mass_g", "-")))
    json.dump(out, open(os.path.join(ROOT, "out", "cad.json"), "w"), separators=(",", ":"))
