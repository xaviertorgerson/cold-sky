"""Run every simulation and write out/model.json (the data the docs and website read)."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M  # noqa: E402


def rounded(x, sig=5):
    if isinstance(x, float):
        return float(f"{x:.{sig}g}")
    if isinstance(x, dict):
        return {k: rounded(v, sig) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rounded(v, sig) for v in x]
    return x


def read_bom():
    rows = []
    with open(os.path.join(M.ROOT, "bom", "pathfinder_bom.csv")) as f:
        for r in csv.DictReader(f):
            r["qty"], r["mass_g"], r["unit_usd"] = int(r["qty"]), float(r["mass_g"]), float(r["unit_usd"])
            r["lead_weeks"] = int(r["lead_weeks"])
            rows.append(r)
    return rows


def read_costs(hardware):
    rows = []
    with open(os.path.join(M.ROOT, "bom", "program_costs.csv")) as f:
        for r in csv.DictReader(f):
            r["usd_low"], r["usd_high"] = float(r["usd_low"]), float(r["usd_high"])
            if r["id"] == "K-01":
                r["usd_low"] = r["usd_high"] = hardware
                r["basis"] = "parts list"
            rows.append(r)
    return rows


def main():
    P = M.load_params()
    D = M.ref_design(P)
    out = {"meta": P["meta"], "params": P, "ref": D}
    out["ref"]["transient"] = M.ref_transient(P, D)
    out["ref"]["montecarlo"] = M.ref_montecarlo(P, D)
    out["ref"]["power_life"] = M.ref_power_life(P, D)
    out["ref"]["panel_trade"] = M.panel_trade(P)
    out["econ"] = M.econ(P, D)
    out["forward"] = M.forward(P)

    bom = read_bom()
    groups = {}
    for r in bom:
        g = groups.setdefault(r["group"], {"mass_g": 0.0, "usd": 0.0, "lines": 0})
        g["mass_g"] += r["qty"] * r["mass_g"]
        g["usd"] += r["qty"] * r["unit_usd"]
        g["lines"] += 1
    dry = sum(g["mass_g"] for g in groups.values()) / 1e3
    hardware = sum(g["usd"] for g in groups.values())
    published = sum(r["qty"] * r["unit_usd"] for r in bom if r["basis"] == "published")
    fin_mass = groups["Payload fin"]["mass_g"] / 1e3
    costs = read_costs(hardware)
    G = M.pf_geometry(P)
    mass = dry * (1 + P["pf"]["mass_margin"])
    out["pf"] = {
        "geometry": G, "power": M.pf_power(P), "thermal": M.pf_thermal(P, G),
        "structure": M.pf_structure(P, fin_mass), "links": M.pf_links(P), "decay": M.pf_decay(P, mass),
        "bom": bom, "groups": groups,
        "mass": {"dry_kg": dry, "margin_kg": mass - dry, "total_kg": mass, "fin_kg": fin_mass},
        "cost": {"hardware": hardware, "published_share": published / hardware, "rows": costs,
                 "low": sum(c["usd_low"] for c in costs), "high": sum(c["usd_high"] for c in costs)},
    }
    # keep two temperature maps for the docs; the website recomputes the rest live
    for mode, c in out["pf"]["thermal"]["modes"].items():
        for name, case in c["cases"].items():
            if not ((mode == "Full power" and name.startswith("Split across")) or (mode == "Design flux" and name.startswith("One module"))):
                case.pop("T")
    os.makedirs(os.path.join(M.ROOT, "out"), exist_ok=True)
    with open(os.path.join(M.ROOT, "out", "model.json"), "w") as f:
        json.dump(rounded(out), f, separators=(",", ":"))
    return out


if __name__ == "__main__":
    o = main()
    r, e, p = o["ref"], o["econ"], o["pf"]
    print("radiator m2", r["radiator"]["area"], "required", round(r["radiator"]["required"], 1))
    print("bridge", [(b[0][:18], round(b[1], 1)) for b in r["radiator"]["bridge"]])
    print("gains kW", [(g[0][:14], round(g[1], 2), round(g[2], 2)) for g in r["radiator"]["gains"]], [round(x, 1) for x in r["radiator"]["gains_total"]], "peak extra", [round(x, 1) for x in r["radiator"]["peak_extra"]])
    print("capacity kW", {k: round(v, 1) for k, v in r["radiator"]["capacity_kw"].items()}, "per deg", round(r["radiator"]["per_deg"] * 100, 2), "margin deg", round(r["radiator"]["margin_deg"], 1), "cooler new", round(r["radiator"]["cooler_when_new"], 1))
    print("orbit", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r["orbit"].items() if k != "year"})
    print("array", {k: round(v, 1) for k, v in r["array"].items()}, "loop", r["loop"], "pipes", r["radiator"]["pipes"], "edge", r["radiator"]["edge_area"])
    print("drag", {k: round(v, 2) for k, v in r["drag"].items()})
    print("builds", {k: (round(v["total"]), round(v["kw_per_t"], 1)) for k, v in r["builds"].items()}, r["per_starship"])
    print("transient", {k: (v["min"], v["max"]) for k, v in r["transient"].items()})
    mc = r["montecarlo"]; print("MC", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in mc.items() if k not in ("hist", "sensitivity")}, mc["sensitivity"][:4])
    pl = r["power_life"]; print("power life", round(pl["fade_per_year"], 4), round(pl["life_avail"], 4), round(pl["worst_avail"], 4), round(pl["eol_july_kw"], 1))
    print("panel", {k: v["pick"] for k, v in r["panel_trade"].items()})
    print("econ", {k: (round(v) if isinstance(v, float) else v) for k, v in e.items() if k not in ("grid", "sensitivity", "fleet")})
    print("sens", [(s[0], round(s[1])) for s in e["sensitivity"]])
    print("fleet", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in e["fleet"].items()})
    f = o["forward"]; print("forward", f["share_crossing"], f["earliest"], f["median"], f["combos"][:4])
    print("pf geom", {k: round(v, 4) for k, v in p["geometry"].items()})
    print("pf power", round(p["power"]["sun_w"], 1), {k: (round(v["eclipse_min"], 1), {m: (round(x["load_w"]), round(x["margin"], 2), round(x["dod"], 2)) for m, x in v["modes"].items()}) for k, v in p["power"]["orbits"].items()})
    th = p["thermal"]; print("pf env", round(th["env_edge_total"], 1), round(th["env_face_total"], 1), "view", round(th["view"], 3), {k: round(v, 1) for k, v in th["env_edge"].items()})
    for m, c in th["modes"].items():
        print(m, c["power"], round(c["flux"]), {k: ([round(b, 1) for b in v["base"]], round(v["mean"], 1), round(v["min"], 1), round(v["eta"], 3), round(v["ttp"], 1), round(v["balance_error"], 3)) for k, v in c["cases"].items()}, [round(b, 1) for b in c["band"]])
    print("pf transient", {k: (v["min"], v["max"]) for k, v in th["transient"].items()}, "C", round(th["heat_capacity"]))
    print("structure", {k: round(v, 1) for k, v in p["structure"].items()})
    print("links", round(p["links"]["range_km"]), {k: round(v["margin"], 1) for k, v in p["links"].items() if k != "range_km"})
    print("decay", p["decay"]["rows"])
    print("mass", {k: round(v, 2) for k, v in p["mass"].items()}, "cost", round(p["cost"]["hardware"]), round(p["cost"]["published_share"], 2), round(p["cost"]["low"]), round(p["cost"]["high"]))
    print("groups", {k: (round(v["mass_g"]), round(v["usd"])) for k, v in p["groups"].items()})
