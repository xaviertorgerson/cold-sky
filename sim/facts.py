"""Turn out/model.json into the formatted numbers the docs quote (out/facts.json)."""
import datetime
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def date(day):
    d = datetime.date(2027, 1, 1) + datetime.timedelta(days=int(day))
    return d.strftime("%B ") + str(d.day)


def usd(x):
    if abs(x) >= 1e9:
        return "$%.1f billion" % (x / 1e9)
    if abs(x) >= 1e6:
        return "$%.2f million" % (x / 1e6)
    return "$%s" % format(round(x), ",")


def facts(m):
    r, e, f, p = m["ref"], m["econ"], m["forward"], m["pf"]
    rad, arr, orb, cap = r["radiator"], r["array"], r["orbit"], r["radiator"]["capacity_kw"]
    g = {k[0]: k for k in rad["gains"]}
    mc, pl = r["montecarlo"], r["power_life"]
    b = r["builds"]
    th, pw, st = p["thermal"], p["power"], p["structure"]
    F = {
        "rev": m["meta"]["rev"],
        "compute_kw": "%.0f" % r["compute_kw"], "load_kw": "%.0f" % r["Q_kw"],
        "area": "%.0f" % rad["area"], "area_required": "%.0f" % rad["required"], "wing_len": "%.1f" % rad["wing_len"], "wing_w": "%.0f" % rad["width"],
        "rad_span": "%.0f" % rad["span"], "array_area": format(round(arr["area"]), ","), "array_wing": "%.1f" % arr["wing_len"], "array_h": "%.0f" % arr["height"],
        "array_span": "%.0f" % arr["span"], "bol_kw": "%.0f" % arr["bol_kw"], "eol_kw": "%.0f" % arr["eol_kw"],
        "area_ratio_pct": "%.0f" % (100 * rad["area"] / arr["area"]),
        "flux_design": "%.0f" % rad["flux_design"], "flux_new": "%.0f" % rad["flux_new"],
        "g_earth": "%.1f" % g["Earth infrared"][2], "g_albedo": "%.1f" % g["Sunlight reflected by Earth"][2], "g_point": "%.1f" % g["Direct Sun, pointing error"][2],
        "g_scatter": "%.1f" % g["Scatter off the solar array"][2], "g_edges": "%.1f" % g["Sunward edges"][2], "g_disc": "%.1f" % g["Width of the Sun's disc"][2],
        "g_total": "%.0f" % rad["gains_total"][1], "g_total_new": "%.0f" % rad["gains_total"][0], "g_earth_share": "%.0f" % (100 * g["Earth infrared"][2] / rad["gains_total"][1]),
        "g_peak": "%.0f" % rad["peak_extra"][1], "radiated_kw": "%.0f" % rad["radiated_kw"], "edge_area": "%.1f" % rad["edge_area"],
        "cap_design": "%.0f" % cap["design_case"], "cap_used": "%.0f" % cap["all_margin_used"], "cap_new": "%.0f" % cap["new_typical"],
        "cap_peak": "%.0f" % cap["aged_albedo_peak"], "cap_edge": "%.0f" % cap["aged_edge_on_to_earth"],
        "cap_edge_gain": "%.0f" % (cap["aged_edge_on_to_earth"] - cap["design_case"]),
        "per_deg": "%.1f" % (100 * rad["per_deg"]), "margin_deg": "%.0f" % rad["margin_deg"], "cooler_new": "%.0f" % abs(rad["cooler_when_new"]),
        "bridge_start": "%.0f" % rad["bridge"][0][1],
        "mc_n": format(mc["n"], ","), "mc_p5": "%.0f" % mc["p5"], "mc_p50": "%.0f" % mc["p50"], "mc_p95": "%.0f" % mc["p95"],
        "mc_short": "%.1f" % (100 * mc["prob_short"]), "mc_ok": "%.1f" % (100 - 100 * mc["prob_short"]), "mc_throttle": "%.1f" % (100 * mc["throttle_p50"]),
        "mc_worst": "%.0f" % (100 * mc["throttle_worst"]), "mc_overtemp": "%.0f" % mc["overtemp_worst_c"],
        "tr_intact_max": "%.0f" % r["transient"]["Margin intact"]["max"], "tr_used_max": "%.0f" % r["transient"]["All margin used"]["max"],
        "fade": "%.1f" % (100 * pl["fade_per_year"]), "life_avail": "%.2f" % (100 * pl["life_avail"]), "worst_avail": "%.0f" % (100 * pl["worst_avail"]),
        "eol_july": "%.0f" % pl["eol_july_kw"],
        "incl": "%.1f" % orb["inclination"], "period": "%.1f" % orb["period_min"], "beta_star": "%.0f" % orb["beta_star"], "beta_min": "%.0f" % orb["beta_min"],
        "ecl_days": "%d" % orb["eclipse_days"], "ecl_first": date(orb["eclipse_first"]), "ecl_last": date(orb["eclipse_last"]),
        "ecl_max": "%.1f" % orb["eclipse_max_min"], "sunlit": "%.1f" % (100 * orb["sunlit_fraction"]), "F_face": "%.2f" % orb["F_face"], "F_edge": "%.2f" % orb["F_edge"],
        "drag_face_mn": "%.1f" % r["drag"]["face_mN"], "drag_face_prop": "%.0f" % r["drag"]["face_prop_kg_yr"], "drag_edge_prop": "%.1f" % r["drag"]["edge_prop_kg_yr"],
        "flow": "%.1f" % r["loop"]["flow_kg_s"], "battery_kwh": "%.0f" % r["loop"]["battery_kwh"], "pipes": format(rad["pipes"], ","),
        "pipe_w": "%.0f" % (r["Q_kw"] * 1e3 / rad["pipes"]), "sun_kw": format(round(arr["sun_kw"]), ","), "refl_kw": "%.0f" % arr["reflected_kw"],
        "array_heat": format(round(arr["heat_kw"]), ","),
        "m_design": "%.1f" % (b["Design"]["total"] / 1e3), "m_proven": "%.1f" % (b["Proven parts"]["total"] / 1e3), "m_stretch": "%.1f" % (b["Stretch"]["total"] / 1e3),
        "m_design_kg": format(round(b["Design"]["total"]), ","), "kwt_design": "%.0f" % b["Design"]["kw_per_t"], "kwt_proven": "%.0f" % b["Proven parts"]["kw_per_t"],
        "kwt_stretch": "%.0f" % b["Stretch"]["kw_per_t"], "ship_lo": "%d" % r["per_starship"][0], "ship_hi": "%d" % r["per_starship"][1],
        "ship_mw_lo": "%.1f" % (r["per_starship"][0] * r["compute_kw"] / 1e3), "ship_mw_hi": "%.1f" % (r["per_starship"][1] * r["compute_kw"] / 1e3),
        "G": format(round(e["G"]), ","), "budget": usd(e["budget"]), "rev_date": m["meta"]["date"], "penalty": usd(e["penalty"]), "ground7": usd(e["ground_7yr"]),
        "hw_target": usd(e["hw_at_target"]), "L_be": "%.0f" % e["launch_breakeven"], "launch_be": usd(e["launch_at_breakeven"]),
        "flight_lo": "%.0f" % (e["starship_flight_breakeven"][0] / 1e6), "flight_hi": "%.0f" % (e["starship_flight_breakeven"][1] / 1e6),
        "today_lo": "%.1f" % (e["today"][0] / 1e6), "today_hi": "%.1f" % (e["today"][1] / 1e6),
        "today_ratio_lo": "%.1f" % (e["today"][0] / e["ground_7yr"]), "today_ratio_hi": "%.1f" % (e["today"][1] / e["ground_7yr"]),
        "L5": "%.0f" % e["sensitivity"][1][1], "L10": "%.0f" % e["sensitivity"][2][1], "Lg50": "%.0f" % e["sensitivity"][3][1], "Lstretch": "%.0f" % e["sensitivity"][4][1],
        "fleet_mw": "%.0f" % e["fleet"]["mw"], "fleet_t": format(round(e["fleet"]["mass_t"]), ","), "fleet_fl_lo": "%d" % e["fleet"]["flights"][0], "fleet_fl_hi": "%d" % e["fleet"]["flights"][1],
        "fleet_ground": "%.1f" % e["fleet"]["ground_bn"], "fleet_today_lo": "%.0f" % e["fleet"]["orbit_today_bn"][0], "fleet_today_hi": "%.0f" % e["fleet"]["orbit_today_bn"][1],
        "fleet_chips": "%.1f" % e["fleet"]["chips_bn"], "c2_sats": format(e["fleet"]["colossus2_sats"], ","),
        "fw_share": "%.0f" % (100 * f["share_crossing"]), "fw_n": "%d" % len(f["combos"]), "fw_cross": "%d" % sum(1 for c in f["combos"] if c[4]),
        "fw_earliest": "%d" % f["earliest"], "fw_median": "%d" % f["median"],
        # pathfinder
        "pf_mass": "%.1f" % p["mass"]["total_kg"], "pf_dry": "%.1f" % p["mass"]["dry_kg"], "pf_fin_mass": "%.1f" % p["mass"]["fin_kg"],
        "pf_sun_w": "%.0f" % pw["sun_w"], "pf_cells": "%d" % pw["cells"], "pf_fin_cm2": "%.0f" % (th["area"] * 1e4), "pf_fin_m2": "%.3f" % th["area"],
        "pf_env": "%.0f" % th["env_edge_total"], "pf_env_face": "%.0f" % th["env_face_total"], "pf_view": "%.0f" % (100 * th["view"]),
        "pf_C": format(round(th["heat_capacity"]), ","), "pf_ecl": "%.0f" % th["eclipse_min"],
        "pf_f_stowed": "%.0f" % st["f_stowed_hz"], "pf_f_dep": "%.0f" % st["f_deployed_hz"], "pf_grms": "%.0f" % st["grms"], "pf_bolt_margin": "%.1f" % st["margin"],
        "pf_range": format(round(p["links"]["range_km"]), ","), "pf_sband_margin": "%.0f" % p["links"]["S-band downlink, 2 Mbps"]["margin"],
        "pf_uhf_margin": "%.0f" % p["links"]["UHF downlink, 9.6 kbps"]["margin"],
        "pf_hw": usd(p["cost"]["hardware"]), "pf_cost_lo": "%.2f" % (p["cost"]["low"] / 1e6), "pf_cost_hi": "%.2f" % (p["cost"]["high"] / 1e6),
        "pf_published": "%.0f" % (100 * p["cost"]["published_share"]), "pf_lines": "%d" % len(p["bom"]),
        "pf_trans_min": "%.0f" % th["transient"]["Keep-warm in shadow"]["min"], "pf_trans_max": "%.0f" % th["transient"]["Keep-warm in shadow"]["max"],
        "pf_trans_idle_min": "%.0f" % th["transient"]["Idle in shadow"]["min"],
    }
    for mode, key in (("Design flux", "d"), ("Full power", "f"), ("Stress", "s")):
        c = th["modes"][mode]
        F["pf_%s_w" % key] = "%.0f" % c["power"]
        F["pf_%s_flux" % key] = "%.0f" % c["flux"]
        F["pf_%s_split" % key] = "%.0f" % c["cases"]["Split across both modules"]["base"][0]
        F["pf_%s_single" % key] = "%.0f" % max(c["cases"]["One module carries the load"]["base"])
        F["pf_%s_face" % key] = "%.0f" % c["cases"]["Split, fin face-on to Earth"]["base"][0]
        F["pf_%s_ttp" % key] = "%.0f" % c["cases"]["Split across both modules"]["ttp"]
        F["pf_%s_lo" % key], F["pf_%s_hi" % key] = "%.0f" % c["band"][0], "%.0f" % c["band"][1]
        F["pf_%s_eta" % key] = "%.0f" % (100 * c["cases"]["Split across both modules"]["eta"])
        F["pf_%s_eta1" % key] = "%.0f" % (100 * c["cases"]["One module carries the load"]["eta"])
    for name, key in (("Mid-morning rideshare", "mm"), ("Dawn-dusk rideshare", "dd"), ("Dawn-dusk, outside eclipse season", "ds")):
        o = pw["orbits"][name]
        F["pf_%s_ecl" % key] = "%.0f" % o["eclipse_min"]
        for mode, mk in (("Design flux", "d"), ("Full power", "f"), ("Stress", "s")):
            F["pf_%s_%s_margin" % (key, mk)] = "%+.0f" % (100 * o["modes"][mode]["margin"])
            F["pf_%s_%s_dod" % (key, mk)] = "%.0f" % (100 * o["modes"][mode]["dod"])
    F["pf_dd_days"] = "%d" % pw["orbits"]["Dawn-dusk rideshare"]["eclipse_days"]
    for row in th["tilt"]:
        F["pf_tilt%d_w" % row[0]] = "%.1f" % row[1]
        F["pf_tilt%d_c" % row[0]] = "%.0f" % row[2]
    for alt, att, yrs in p["decay"]["rows"]:
        k = {"Flying normally": "fly", "Wings and fin broadside to the airflow": "drag", "Tumbling, nothing deployed": "dead"}[att]
        for lab, y in zip(("quiet", "avg", "active"), yrs):
            F["pf_decay_%d_%s_%s" % (alt, k, lab)] = "%.1f" % y
    F["pf_view_loss"] = "%.0f" % (100 - 100 * th["view"])
    F["pf_dd_free"] = "%d" % (365 - pw["orbits"]["Dawn-dusk rideshare"]["eclipse_days"])
    F["pf_f_single_delta"] = "%.0f" % (max(th["modes"]["Full power"]["cases"]["One module carries the load"]["base"]) - th["modes"]["Full power"]["cases"]["Split across both modules"]["base"][0])
    rows = r["transient"]["Margin intact"]["rows"]
    T = orb["period_min"]
    t_end = 2 * T + T / 2 + orb["eclipse_max_min"] / 2        # shadow exit in the plotted orbit
    steady = max(x[1] for x in rows) - 3.0
    rec = [x[0] for x in rows if x[0] > t_end and x[1] >= steady]
    F["tr_recover_min"] = "%.0f" % ((rec[0] - t_end) if rec else 0)
    F["sun_total"] = "%.0f" % (g["Sunlight reflected by Earth"][2] + g["Direct Sun, pointing error"][2] + g["Scatter off the solar array"][2] + g["Sunward edges"][2] + g["Width of the Sun's disc"][2])
    hv, dm, gwd, gwh, lc = r["hot"], r["demo"], e["gw"]["Design"], e["gw"]["Hot-chip"], e["learning"]
    bh = r["builds"]["Hot-chip"]
    F.update({"hot_tc": "%d" % hv["coolant_in_c"], "hot_area": "%.0f" % hv["area"], "hot_wing": "%.1f" % hv["wing_len"], "hot_flux": "%.0f" % hv["flux"],
              "hot_cap": "%.0f" % hv["capacity_kw"], "hot_mass": "%.1f" % (bh["total"] / 1e3), "hot_kwt": "%.0f" % bh["kw_per_t"],
              "hot_prop": "%.0f" % hv["extra_prop_kg"], "hot_ship_lo": "%d" % hv["per_starship"][0], "hot_ship_hi": "%d" % hv["per_starship"][1],
              "hot_L_be": "%.0f" % gwh["breakeven_L"], "hot_area_cut": "%.0f" % (100 * (1 - hv["area"] / rad["area"])),
              "hot_mass_cut": "%.0f" % (100 * (1 - bh["total"] / b["Design"]["total"])),
              "array_share": "%.0f" % (100 * b["Design"]["Solar array"] / b["Design"]["total"]),
              "rad_share": "%.0f" % (100 * b["Design"]["Radiator"] / b["Design"]["total"]),
              "demo_kw": "%.0f" % dm["compute_kw"], "demo_rad": "%.0f" % dm["radiator_m2"], "demo_arr": "%.0f" % dm["array_m2"],
              "gw_n": format(gwd["sats"], ","), "gw_t": format(round(gwd["mass_t"]), ","), "gw_fl_lo": "%d" % gwd["flights"][0], "gw_fl_hi": "%d" % gwd["flights"][1],
              "gw_chips": "%.1f" % gwd["chips_bn"], "gw_ground": "%.1f" % gwd["ground_bn"], "gw_today_lo": "%.0f" % gwd["today_bn"][0], "gw_today_hi": "%.0f" % gwd["today_bn"][1],
              "gw_learn": "%.1f" % gwd["learning_bn"], "gw_years_prod": "%.1f" % gwd["years_production"],
              "gw_years_52": "%.1f" % gwd["years_launch"][0], "gw_years_150": "%.1f" % gwd["years_launch"][1],
              "gw_total_ground": "%.1f" % (gwd["chips_bn"] + gwd["ground_bn"]), "gw_total_today_lo": "%.0f" % (gwd["chips_bn"] + gwd["today_bn"][0]),
              "gw_total_today_hi": "%.0f" % (gwd["chips_bn"] + gwd["today_bn"][1]),
              "lc_first": format(round(lc["first"]), ","), "lc_avg": "%.0f" % lc["avg"], "lc_1000": "%.0f" % lc["rows"][3][1], "lc_10000": "%.0f" % lc["rows"][6][1]})
    sh = r["shield"]
    F.update({"sh_direct": "%.1f" % sh["direct_kw"], "sh_area_saved": "%.0f" % sh["area_saved"], "sh_visor_w": "%.2f" % sh["visor_width_m"],
              "sh_visor_area": "%.0f" % sh["visor_area_m2"], "sh_p5": "%.0f" % sh["point5_kw"], "sh_p10": "%.0f" % sh["point10_kw"],
              "sh_back": "%.0f" % sh["array_back_w_m2"], "sh_behind": "%.0f" % sh["behind_array_kw"], "sh_surface": "%.0f" % sh["surface_m2"],
              "sh_edge_share": "%.1f" % (100 * rad["edge_area"] / sh["surface_m2"])})
    if "cad" in m:
        c = m["cad"]["pathfinder"]
        F["cad_parts"] = "%d" % len(c["parts"])
        F["cad_instances"] = "%d" % len(c["instances"])
        F["cad_protrusion"] = "%.1f" % max(c["envelope"]["protrusion_x"], c["envelope"]["protrusion_y"])
        F["cad_span"] = "%.2f" % ((c["bbox_deployed"][1][0] - c["bbox_deployed"][0][0]) / 1e3)
        F["cad_tail"] = "%.0f" % (-c["bbox_deployed"][0][1] - 113.15)
    return F


if __name__ == "__main__":
    m = json.load(open(os.path.join(ROOT, "out", "model.json")))
    cad = os.path.join(ROOT, "out", "cad.json")
    if os.path.exists(cad):
        m["cad"] = json.load(open(cad))
    F = facts(m)
    json.dump(F, open(os.path.join(ROOT, "out", "facts.json"), "w"), indent=1)
    print(len(F), "facts")
    print(" | ".join("%s=%s" % kv for kv in F.items()))
