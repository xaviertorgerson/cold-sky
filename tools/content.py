"""Shared content layer: loads model outputs and turns docs/src/*.md into
final Markdown (docs/) or into HTML sections for the website.

One source for the words, one source for the numbers.
"""
import csv
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import facts as FACTS  # noqa: E402

PAGES = [  # slug, source file, nav label, one-line description
    ("physics", "01-physics.md", "Physics", "How heat leaves a spacecraft, and why server-temperature radiators are small."),
    ("design", "02-design.md", "Reference design", "CS-200: the production unit, in a conservative and a hot-chip variant."),
    ("thermal", "03-thermal.md", "Thermal proof", "Every watt absorbed, the margin policy and what happens if the model is wrong."),
    ("economics", "04-economics.md", "Economics", "One gigawatt in orbit against one on the ground, with learning and launch cadence."),
    ("outlook", "05-outlook.md", "Outlook", "Scenarios for launch, build cost, mass and ground cost to 2040."),
    ("benchmarks", "06-benchmarks.md", "Benchmarks", "CS-200 beside SpaceX AI1, Google Suncatcher, Starcloud and the Space Station."),
    ("proof", "07-proof.md", "Proof ladder", "Four steps from a vacuum chamber to production, each retiring a named risk."),
    ("background", "08-background.md", "Background", "How satellites get built, from Mark Rober's SAT GUS to the Starlink line."),
    ("open", "09-open.md", "Open items", "What remains unproven and how each item closes."),
    ("sources", "10-sources.md", "Sources and files", "Every source, the repository map and the change log."),
]
APPENDIX = [("appendix-pathfinder", "appendix-pathfinder.md"), ("appendix-build", "appendix-build.md")]


def load():
    m = json.load(open(os.path.join(ROOT, "out", "model.json")))
    cad_path = os.path.join(ROOT, "out", "cad.json")
    if os.path.exists(cad_path):
        m["cad"] = json.load(open(cad_path))
    D = {"m": m, "F": FACTS.facts(m)}
    D["sources"] = json.load(open(os.path.join(ROOT, "design", "sources.json")))
    D["src_index"] = {s["id"]: i + 1 for i, s in enumerate(D["sources"])}
    D["reqs"] = list(csv.DictReader(open(os.path.join(ROOT, "design", "requirements.csv"))))
    D["open"] = list(csv.DictReader(open(os.path.join(ROOT, "design", "open_items.csv"))))
    D["tables"] = tables(D)
    return D


def n0(x):
    return format(round(x), ",")


def tables(D):
    m, F = D["m"], D["F"]
    r, e, f, p = m["ref"], m["econ"], m["forward"], m["pf"]
    P = m["params"]
    T = {}
    T["glance"] = {"head": ["Item", "Value"], "rows": [
        ["Compute", "%s kW, one rack-class computer with 72 GPUs" % F["compute_kw"]],
        ["Total electrical load", "%s kW" % F["load_kw"]],
        ["Solar array", "%s m², two wings of %s × %s m. %s kW new, %s kW at year 7" % (F["array_area"], F["array_wing"], F["array_h"], F["bol_kw"], F["eol_kw"])],
        ["Radiator", "%s m², two wings of %s × %s m, both faces radiating" % (F["area"], F["wing_len"], F["wing_w"])],
        ["Coolant", "45 °C into the computer, 60 °C out, %s kg/s in two independent loops" % F["flow"]],
        ["Orbit", "550 km dawn-dusk sun-synchronous, %s° inclination, sunlit %s%% of the year" % (F["incl"], F["sunlit"])],
        ["Design life", "7 years"],
        ["Launch mass", "%s t including 10%% margin, %s kW of compute per tonne" % (F["m_design"], F["kwt_design"])],
        ["Per Starship", "%s to %s satellites, %s to %s MW of compute" % (F["ship_lo"], F["ship_hi"], F["ship_mw_lo"], F["ship_mw_hi"])],
    ]}
    hk = r["housekeeping_kw"]
    T["flow"] = {"head": ["Step", "Power"], "num": [1], "rows": [
        ["Sunlight landing on the array", "%s kW" % F["sun_kw"]],
        ["Reflected by the array", "%s kW" % F["refl_kw"]],
        ["Converted to electricity", "%s kW new, %s kW at year 7" % (F["bol_kw"], F["eol_kw"])],
        ["Radiated by the array itself, from both faces", "%s kW" % F["array_heat"]],
        ["Used by the computer", "%s kW" % F["compute_kw"]],
    ] + [[k, "%d kW" % v] for k, v in hk.items()] + [
        ["Heat carried to the radiator by the coolant", "%s kW" % F["load_kw"]],
        ["Heat the radiator absorbs from its surroundings at year 7", "%s kW" % F["g_total"]],
        ["Radiated by the radiator in the worst case", "%s kW" % F["radiated_kw"]],
    ]}
    T["panel"] = {"head": ["Build", "Radiating sheet", "Heat-pipe spacing", "Fin efficiency", "Mass per m²"], "num": [2, 3, 4],
                  "rows": [[k.split(":")[0], k.split(": ")[1].capitalize() + ", %.2g mm" % P["ref"]["panel_options"][k]["t_mm"], "%d mm" % v["pick"][0],
                            "%.0f%%" % (100 * v["pick"][1]), "%.1f kg" % v["pick"][2]] for k, v in r["panel_trade"].items()],
                  "note": "Mass includes the sheet, heat pipes, white coating on both faces, headers, hinges and booms. These are estimates until a panel is built and weighed."}
    order = ["Computer", "Solar array", "Radiator", "Bus and everything else", "Margin"]
    T["mass"] = {"head": ["Build"] + order + ["Total", "kW per tonne"], "num": list(range(1, 8)),
                 "rows": [[k] + [n0(b[o]) for o in order] + [n0(b["total"]), "%.0f" % b["kw_per_t"]] for k, b in r["builds"].items()],
                 "note": "Masses in kg. Proven parts: 100 W/kg array and 5 kg/m² radiator. Design: 250 W/kg and 3.0 kg/m². Stretch: 400 W/kg, 2.4 kg/m² and a 600 kg computer."}
    for tier, key in (("ref", "req-ref"), ("pf", "req-pf")):
        T[key] = {"head": ["ID", "Requirement", "Verified by"], "rows": [[q["id"], q["text"], q["verify"]] for q in D["reqs"] if q["tier"] == tier]}
    g = r["radiator"]
    T["gains"] = {"head": ["Source", "New coating", "Year 7"], "num": [1, 2],
                  "rows": [[k, "%.1f kW" % a if a >= 0.05 else "under 0.01 kW", "%.1f kW" % b if b >= 0.05 else "under 0.01 kW"] for k, a, b in g["gains"]]
                  + [["Total, sustained", "%.1f kW" % g["gains_total"][0], "%.1f kW" % g["gains_total"][1]],
                     ["Extra while reflected sunlight peaks", "%.0f kW" % g["peak_extra"][0], "%.0f kW" % g["peak_extra"][1]]],
                  "note": "330 m² of panel, hot Earth (260 W/m²), one face toward Earth."}
    run = 0.0
    rows = []
    for name, v in g["bridge"]:
        run += v
        rows.append([name, ("%.0f m²" % v) if not rows else ("+%.1f m²" % v), "%.0f m²" % run])
    T["bridge"] = {"head": ["Step", "Change", "Running total"], "num": [1, 2], "rows": rows}
    T["mc-inputs"] = {"head": ["Input", "Range sampled", "Effect on capacity"], "rows": [
        ["Model error multiplier", "normal, ±4% (1 σ)", ""], ["Fin efficiency", "normal, 0.92 ± 0.02", ""], ["View to space", "normal, 0.95 ± 0.015", ""],
        ["Emissivity at year 7", "normal, 0.87 ± 0.015", ""], ["Earth infrared, W/m2", "uniform, 237 to 265 W/m²", ""],
        ["Solar absorptance at year 7", "uniform, 0.20 to 0.40", ""], ["Coolant-to-surface drop, K", "normal, 4 ± 1 K", ""],
        ["Heat pipes lost", "uniform, 0 to 5%", ""], ["Pointing error, deg", "0.5° plus half-normal, 1° (1 σ)", ""]]}
    sens = dict(r["montecarlo"]["sensitivity"])
    for row in T["mc-inputs"]["rows"]:
        c = abs(sens.get(row[0], 0))
        row[2] = "strong" if c > 0.4 else "moderate" if c > 0.2 else "weak"
        row[0] = row[0].replace(", W/m2", "").replace(", K", "").replace(", deg", "")
    T["sensitivity"] = {"head": ["Case", "Launch price that breaks even"], "num": [1],
                        "rows": [[s[0], ("$%s per kg" % n0(s[1])) if s[1] > 0 else "never"] for s in e["sensitivity"]],
                        "note": "Build cost $450 per kg of satellite without computer unless the row says otherwise."}
    fl = e["fleet"]
    T["fleet"] = {"head": ["", "Ground", "Orbit today", "Orbit at break-even"], "num": [1, 2, 3], "rows": [
        ["Chips", "$%.1f billion" % fl["chips_bn"], "$%.1f billion" % fl["chips_bn"], "$%.1f billion" % fl["chips_bn"]],
        ["Everything else, 7 years", "$%.1f billion" % fl["ground_bn"], "$%.0f to $%.0f billion" % tuple(fl["orbit_today_bn"]), "$%.1f billion" % fl["orbit_target_bn"]],
        ["Mass to orbit", "", "%s t" % n0(fl["mass_t"]), "%s t" % n0(fl["mass_t"])],
        ["Starship flights", "", "%d to %d" % tuple(fl["flights"]), "%d to %d" % tuple(fl["flights"])]],
        "note": "4,000 satellites, %s MW of compute. Chips priced at $5.89 million per computer on both sides, an assumption." % F["fleet_mw"]}
    FW = P["forward"]
    rows = []
    names = {"launch_per_kg": "Launch, $ per kg", "build_per_kg": "Build, $ per kg without computer", "kg_per_kw": "Mass, kg per kW of compute",
             "ground_off_rack": "Ground build cost, $ per kW"}
    for grp, label in names.items():
        for name, knots in FW[grp].items():
            rows.append([label, name, "; ".join("%d: %s" % (y, n0(v) if v > 100 else "%g" % v) for y, v in knots)])
    T["forward"] = {"head": ["Driver", "Scenario", "Path"], "rows": rows}
    th, pw = p["thermal"], p["power"]
    T["pf-glance"] = {"head": ["Item", "Value"], "rows": [
        ["Form", "16U CubeSat, 226.3 × 226.3 × 454 mm stowed, %s m across the wings" % F.get("cad_span", "1.08")],
        ["Mass", "%s kg including 20%% margin" % F["pf_mass"]],
        ["Radiator fin", "209 × 430 × 3 mm aluminium, white on both faces, %s cm² of panel" % F["pf_fin_cm2"]],
        ["Payload", "Two compute modules, 15 to 75 W each, bolted to the fin"],
        ["Solar array", "%s cells on five panels, %s W in sunlight at end of life" % (F["pf_cells"], F["pf_sun_w"])],
        ["Battery", "160 Wh"],
        ["Pointing", "Three-axis: reaction wheels, magnetorquers, star tracker"],
        ["Radio", "UHF for commands, S-band for data"],
        ["Orbit", "500 to 525 km sun-synchronous. Dawn-dusk preferred"],
        ["Mission", "90 days for the six experiments, coating coupons tracked until re-entry"]]}
    T["pf-glance"]["rows"][0][1] = "16U CubeSat, 226.3 × 226.3 × 454 mm stowed"
    rows = []
    for mode, c in th["modes"].items():
        cs = c["cases"]
        rows.append([mode, "%.0f W" % c["power"], "%.0f W" % c["flux"], "%.0f °C" % cs["Split across both modules"]["base"][0],
                     "%.0f to %.0f °C" % tuple(c["band"]), "%.0f °C" % cs["Split, fin face-on to Earth"]["base"][0],
                     "%.0f °C" % max(cs["One module carries the load"]["base"])])
    T["pf-thermal"] = {"head": ["Case", "Payload", "Per m² of panel", "Module seat, edge-on to Earth", "Pass band", "Face toward Earth", "One module alone"],
                       "num": [1, 2, 3, 4, 5, 6], "rows": rows,
                       "note": "Steady state, sunlit, new coating. The pass band covers cold and hot Earth, coating absorptance from 0.20 to 0.30 and emissivity from 0.85 to 0.90."}
    rows = []
    for name, o in pw["orbits"].items():
        for mode in ("Design flux", "Full power", "Stress"):
            x = o["modes"][mode]
            rows.append([name, "%.0f min" % o["eclipse_min"], mode, "%.0f W" % x["load_w"], "%+.0f%%" % (100 * x["margin"]), "%.0f%%" % (100 * x["dod"])])
    T["pf-power"] = {"head": ["Orbit", "Shadow per orbit", "Case", "Load in sunlight", "Power margin", "Battery depth of discharge"], "num": [1, 3, 4, 5], "rows": rows,
                     "note": "Load in sunlight includes the bus (18 W), converter losses and recharging the battery after the shadow pass. Array output %s W." % F["pf_sun_w"]}
    T["pf-decay"] = {"head": ["Insertion altitude", "Condition", "Quiet Sun", "Average Sun", "Active Sun"], "num": [2, 3, 4],
                     "rows": [["%d km" % a, att] + ["%.1f yr" % y for y in yrs] for a, att, yrs in p["decay"]["rows"] if a in (500, 525, 550)],
                     "note": "Years to re-entry. Exponential atmosphere scaled by 0.3, 1 and 3 for solar activity. Good to a factor of two."}
    T["bom-groups"] = {"head": ["Group", "Lines", "Mass", "Cost"], "num": [1, 2, 3],
                       "rows": [[k, "%d" % v["lines"], "%.2f kg" % (v["mass_g"] / 1e3), "$%s" % n0(v["usd"])] for k, v in p["groups"].items()]
                       + [["Total before margin", "%d" % len(p["bom"]), "%.2f kg" % p["mass"]["dry_kg"], "$%s" % n0(p["cost"]["hardware"])]]}
    T["make"] = {"head": ["Part", "Qty", "Stock", "Process", "Key requirement"],
                 "rows": [[b["item"], str(b["qty"]), b["candidate"], b["process"], b["notes"]] for b in p["bom"] if b["make_buy"] == "make" and b["process"]]}
    T["cost"] = {"head": ["Item", "Low", "High", "Basis"], "num": [1, 2],
                 "rows": [[c["item"], "$%s" % n0(c["usd_low"]), "$%s" % n0(c["usd_high"]), c["basis"]] for c in p["cost"]["rows"]]
                 + [["Total without labour", "$%s" % n0(p["cost"]["low"]), "$%s" % n0(p["cost"]["high"]), ""]]}
    hv, bh, bd = r["hot"], r["builds"]["Hot-chip"], r["builds"]["Design"]
    T["variants"] = {"head": ["", "Conservative (baseline)", "Hot-chip"], "rows": [
        ["Coolant into the computer", "45 °C", "%d °C" % hv["coolant_in_c"]],
        ["Radiator and Earth", "One face toward Earth", "Edge-on to Earth"],
        ["Radiator area", "%s m²" % F["area"], "%s m²" % F["hot_area"]],
        ["Radiator wings", "%s × 6 m" % F["wing_len"], "%s × 6 m" % F["hot_wing"]],
        ["Heat per m², worst case", "%s W" % F["flux_design"], "%s W" % F["hot_flux"]],
        ["Extra propellant over 7 years", "", "%s kg" % F["hot_prop"]],
        ["Launch mass", "%s t" % F["m_design"], "%s t" % F["hot_mass"]],
        ["Compute per tonne", "%s kW" % F["kwt_design"], "%s kW" % F["hot_kwt"]],
        ["Per Starship", "%s to %s" % (F["ship_lo"], F["ship_hi"]), "%s to %s" % (F["hot_ship_lo"], F["hot_ship_hi"])],
        ["Launch price that breaks even", "$%s per kg" % F["L_be"], "$%s per kg" % F["hot_L_be"]]]}
    T["coolant-grid"] = {"head": ["Coolant into the computer", "One face toward Earth", "Edge-on to Earth"], "num": [1, 2],
                         "rows": [["%d °C" % g[0], "%.0f m²" % g[1], "%.0f m²" % g[2]] for g in hv["grid"]],
                         "note": "Radiator area for 200 kW at year 7, hot Earth, with the 10% margin and 3% of heat pipes lost."}
    rows = []
    for k, lab in (("Design", "Conservative"), ("Hot-chip", "Hot-chip")):
        g = e["gw"][k]
        rows.append([lab, format(g["sats"], ","), "%s t" % n0(g["mass_t"]), "%d to %d" % tuple(g["flights"]),
                     "$%.0f to $%.0f billion" % tuple(g["today_bn"]), "$%.0f per kg" % g["breakeven_L"]])
    T["gw"] = {"head": ["Variant", "Satellites", "Launch mass", "Starship flights", "Orbit, everything but chips, today", "Launch price that breaks even"],
               "num": [1, 2], "rows": rows + [["Ground", "", "", "", "$%.1f billion" % e["gw"]["Design"]["ground_bn"], ""]],
               "note": "One gigawatt of compute for seven years. Chips add $%.1f billion on either side." % e["gw"]["Design"]["chips_bn"]}
    T["learning"] = {"head": ["Satellite number", "Build cost per kg, without computer"], "num": [1],
                     "rows": [[n0(u), "$%s" % n0(c)] for u, c in e["learning"]["rows"]],
                     "note": "15% cheaper each time cumulative output doubles. An assumption, anchored at $450 per kg for the 2,000th satellite."}
    T["bench"] = {"head": ["", "CS-200", "CS-200 hot-chip", "SpaceX AI1", "Google Suncatcher prototype", "Starcloud-1", "Space Station"], "rows": [
        ["Status", "Design", "Design", "Published design", "In orbit since October 2026", "In orbit since November 2025", "Flying"],
        ["Compute", "%s kW" % F["compute_kw"], "%s kW" % F["compute_kw"], "175 kW average, 250 kW peak", "Four TPUs, one at a time", "One H100 GPU", "None"],
        ["Solar", "%s kW new" % F["bol_kw"], "%s kW new" % F["bol_kw"], "210 kW", "About 1 kW", "Not published", ""],
        ["Radiator", "%s m²" % F["area"], "%s m²" % F["hot_area"], "160 m²", "Not published", "Not published", "422 m²"],
        ["Heat per m² of radiator", "%s W" % F["flux_design"], "%s W" % F["hot_flux"], "About 1,090 W", "", "", "About 166 W"],
        ["Mass", "%s t" % F["m_design"], "%s t" % F["hot_mass"], "Not published", "Refrigerator-sized", "About 60 kg", ""],
        ["Compute per tonne", "%s kW" % F["kwt_design"], "%s kW" % F["hot_kwt"], "About 75 kW", "", "", ""]],
        "note": "AI1 figures as reported by Tom's Hardware and Not a Tesla App. AI1 heat per m² is average compute divided by radiator area."}
    T["ladder"] = {"head": ["Step", "What it retires", "Estimated cost", "Time"], "rows": [
        ["1. Radiator wing section in a vacuum chamber", "Panel mass of 3 kg per m², fin efficiency, the radiation model", "$3 to $8 million", "12 to 18 months"],
        ["2. A few kilowatts in orbit", "Pumped loop in weightlessness, coating ageing, radiation on data-center chips, edge-on pointing, hot coolant", "$25 to $60 million with launch", "2 to 3 years"],
        ["3. First CS-200s", "Wing deployment, rack-class computer in orbit, laser links, real fade rates", "$60 to $150 million each", "3 to 4 years"],
        ["4. Production", "Build and launch prices", "See economics", "From year 4 or 5"]]}
    T["open"] = {"head": ["ID", "Open item", "Applies to", "How it closes"], "rows": [[o["id"], o["item"], o["tier"], o["closes_by"]] for o in D["open"]]}
    return T


def md_table(t):
    out = ["| " + " | ".join(t["head"]) + " |", "|" + "|".join("---:" if i in t.get("num", []) else "---" for i in range(len(t["head"]))) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in t["rows"]]
    if t.get("note"):
        out += ["", "*" + t["note"] + "*"]
    return "\n".join(out)


def html_table(t):
    num = t.get("num", [])
    h = ["<div class='tw'><table><thead><tr>"]
    h += ["<th%s>%s</th>" % (" class='n'" if i in num else "", html.escape(c)) for i, c in enumerate(t["head"])]
    h.append("</tr></thead><tbody>")
    for row in t["rows"]:
        h.append("<tr>" + "".join("<td%s>%s</td>" % (" class='n'" if i in num else "", html.escape(str(c))) for i, c in enumerate(row)) + "</tr>")
    h.append("</tbody></table></div>")
    if t.get("note"):
        h.append("<p class='note'>%s</p>" % html.escape(t["note"]))
    return "".join(h)


def sources_md(D):
    out = []
    for s in D["sources"]:
        n = D["src_index"][s["id"]]
        link = "[%s](%s)" % (s["title"], s["url"]) if s["url"] else s["title"]
        out.append('%d. <a id="s%d"></a>%s. %s. %s' % (n, n, link, s["publisher"], s["used"]))
    return "\n".join(out)


def fill(src_text, D):
    """Substitute {facts}. Double braces are not used anywhere in the sources."""
    return src_text.format_map(D["F"])


def to_docs_md(name, D):
    text = fill(open(os.path.join(ROOT, "docs", "src", name)).read(), D)
    files = {slug: f for slug, f, _, _ in PAGES}
    files.update(dict(APPENDIX))
    text = re.sub(r"\(page:([a-z]+)\)", lambda mm: "(%s)" % files[mm.group(1)], text)
    text = re.sub(r"\[@([a-z0-9-]+)\]", lambda mm: "[[%d]](10-sources.md#s%d)" % (D["src_index"][mm.group(1)], D["src_index"][mm.group(1)]), text)
    text = re.sub(r"<!-- table:([a-z-]+) -->", lambda mm: md_table(D["tables"][mm.group(1)]), text)
    text = re.sub(r"<!-- widget:([a-z-]+) -->\n?", "", text)
    text = text.replace("<!-- sources -->", sources_md(D))
    return "<!-- Generated from docs/src/%s by tools/content.py. Edit the source, not this file. -->\n\n%s" % (name, text)


if __name__ == "__main__":
    D = load()
    for slug, name in APPENDIX:
        with open(os.path.join(ROOT, "docs", name), "w") as fh:
            fh.write(to_docs_md(name, D))
    for slug, name, _, _ in PAGES:
        with open(os.path.join(ROOT, "docs", name), "w") as fh:
            fh.write(to_docs_md(name, D))
    print("rendered", len(PAGES), "docs with", len(D["F"]), "facts and", len(D["tables"]), "tables")
