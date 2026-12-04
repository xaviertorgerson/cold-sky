"""Checks on the model. Run after sim/run_all.py:  python3 sim/test_model.py

out/model.json stores five significant figures, so balance checks allow for that rounding.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M  # noqa: E402

m = json.load(open(os.path.join(M.ROOT, "out", "model.json")))
P, r, e, p = m["params"], m["ref"], m["econ"], m["pf"]
checks = []


def check(name, ok, detail=""):
    checks.append(ok)
    print(("ok   " if ok else "FAIL ") + name + ("  " + str(detail) if detail else ""))


# physics identities
check("black body at 300 K radiates 459 W/m2", abs(M.SIG * 300 ** 4 - 459.3) < 0.1)
check("face-on Earth view factor equals (Re/a)^2", abs(M.earth_view(550, 0) - (M.RE / (M.RE + 550)) ** 2) < 1e-12)
check("view factor falls to zero past the horizon", M.earth_view(550, 179) == 0.0)
check("view factor is continuous where the plate starts to cut the horizon",
      abs(M.earth_view(550, 22.9) - M.earth_view(550, 23.1)) < 2e-3)
check("no eclipse above the critical beta angle", M.eclipse_fraction(68, 550) == 0 and M.eclipse_fraction(66, 550) > 0)
check("sun-synchronous inclination near 97.6 deg", abs(M.sso_inclination(550) - 97.58) < 0.05, round(M.sso_inclination(550), 3))
check("orbit period near 95.5 min", abs(M.period_s(550) / 60 - 95.5) < 0.1)
# reference design
rad = r["radiator"]
check("bridge steps add up to the built area", abs(sum(b[1] for b in rad["bridge"]) - rad["area"]) < 0.05)
check("built area covers the requirement", rad["area"] >= rad["required"], (rad["required"], rad["area"]))
check("heat balance: radiated = load + absorbed", abs(rad["radiated_kw"] - r["Q_kw"] - rad["absorbed_kw"]) < 0.05)
check("design-case capacity exceeds the load by the margin", rad["capacity_kw"]["design_case"] >= r["Q_kw"] * (1 + P["ref"]["margin"]))
check("capacity with all margin used still covers the load", rad["capacity_kw"]["all_margin_used"] >= r["Q_kw"])
check("edge-on-to-Earth attitude rejects more than face-on", rad["capacity_kw"]["aged_edge_on_to_earth"] > rad["capacity_kw"]["design_case"])
check("Earth infrared is the largest gain", rad["gains"][0][2] == max(g[2] for g in rad["gains"]))
check("array at year 7 meets the load", abs(r["array"]["eol_kw"] - r["Q_kw"]) < 1e-6)
check("coolant flow closes the heat balance", abs(r["loop"]["flow_kg_s"] * P["ref"]["coolant_cp_kj"] * 15 - r["Q_kw"]) < 0.05)
for name, b in r["builds"].items():
    parts = sum(b[k] for k in ("Computer", "Solar array", "Radiator", "Bus and everything else", "Margin"))
    check("mass budget adds up: " + name, abs(parts - b["total"]) < 0.5, round(b["total"]))
mc = r["montecarlo"]
check("Monte Carlo: at least 95% of runs hold full power", mc["prob_short"] < 0.05, mc["prob_short"])
check("Monte Carlo histogram accounts for nearly every run", sum(h[1] for h in mc["hist"]) > 0.995 * mc["n"])
check("transient: margin-intact loop stays under 45 C", r["transient"]["Margin intact"]["max"] < 45)
check("transient: bypass holds the loop near 20 C in shadow", r["transient"]["Margin intact"]["min"] > 19)
sh = r["shield"]
check("hiding the radiator behind the array absorbs more than the stray sunlight it avoids", sh["behind_array_kw"] > 3 * sh["direct_kw"], (round(sh["behind_array_kw"], 1), round(sh["direct_kw"], 1)))
check("a visor saves less than 5% of the radiator", 0 < sh["area_saved"] < 0.05 * rad["area"], round(sh["area_saved"], 1))
hv = r["hot"]
check("hot-chip radiator is smaller than the baseline", hv["area"] < rad["area"], hv["area"])
check("hot-chip radiator covers its requirement", hv["area"] >= hv["required"])
check("hot-chip capacity exceeds the load with margin", hv["capacity_kw"] >= r["Q_kw"] * (1 + P["ref"]["margin"]) * (1 - P["ref"]["pipes_lost"]) * 0.99)
g = e["gw"]["Design"]
check("one gigawatt of satellites delivers at least 1 GW", g["sats"] * P["ref"]["compute_kw"] >= 1e6)
check("learning curve averages within 10% of the target", abs(e["learning"]["avg"] / P["econ"]["build_target_per_kg"] - 1) < 0.1, round(e["learning"]["avg"]))
# economics
d = r["builds"]["Design"]
L = e["launch_breakeven"]
orbit = P["econ"]["build_target_per_kg"] * d["noncompute"] + L * d["total"] + e["penalty"]
check("break-even launch price makes orbit equal ground", abs(orbit / e["ground_7yr"] - 1) < 1e-3, round(L, 1))
check("today's orbit bill exceeds twice the ground bill", e["today"][0] > 2 * e["ground_7yr"])
check("forward: every crossover is a true crossover",
      all(c[4] is None or M.forward_cost(P, c[4], c[0], c[1], c[2], c[3])[0] <= M.forward_cost(P, c[4], c[0], c[1], c[2], c[3])[1] for c in m["forward"]["combos"]))
# pathfinder
th = p["thermal"]
for mode, c in th["modes"].items():
    for name, case in c["cases"].items():
        check("fin heat balance closes: %s, %s" % (mode, name), abs(case["balance_error"]) < 0.02 * c["power"], round(case["balance_error"], 3))
full = th["modes"]["Full power"]
check("full-power flux matches the reference radiator when new (within 5%)", abs(full["flux"] / rad["flux_new"] - 1) < 0.05, (round(full["flux"]), round(rad["flux_new"])))
check("design flux matches the reference worst case (within 5%)", abs(th["modes"]["Design flux"]["flux"] / rad["flux_design"] - 1) < 0.05)
check("module plate stays under its limit in every two-module case",
      all(c["cases"]["Split across both modules"]["ttp"] < P["pf"]["ttp_limit_c"] for c in th["modes"].values()))
check("design flux has positive power margin in a mid-morning orbit", p["power"]["orbits"]["Mid-morning rideshare"]["modes"]["Design flux"]["margin"] > 0)
check("mass with margin is 16 kg or less", p["mass"]["total_kg"] <= 16, round(p["mass"]["total_kg"], 2))
check("link margins are at least 6 dB", all(v["margin"] >= 6 for k, v in p["links"].items() if k != "range_km"))
check("fin view factors are small and positive", 0 < p["geometry"]["F_in_wing"] < 0.1 and 0 < p["geometry"]["F_in_closeout"] < 0.3)
cad_path = os.path.join(M.ROOT, "out", "cad.json")
if os.path.exists(cad_path):
    env = json.load(open(cad_path))["pathfinder"]["envelope"]
    check("stowed parts stay within 6.5 mm of the rails", max(env["protrusion_x"], env["protrusion_y"]) <= env["limit"], env)
    check("stowed length is 454 mm", abs(env["length_z"] - 454) < 0.01)
print("%d checks, %d failed" % (len(checks), checks.count(False)))
sys.exit(1 if False in checks else 0)
