"""Cold Sky reference model.

Every number in the docs and on the website is computed here from
design/params.json. Plain Python + numpy, no hidden state.

Conventions
-----------
* Radiator area means panel area. A panel radiates from both faces.
* Environment loads are in W per m2 of panel (both faces added together).
* Temperatures are deg C at interfaces and kelvin inside formulas.
"""
import json
import math
import os

import numpy as np

SIG = 5.670374e-8   # Stefan-Boltzmann constant, W/m2K4
S0 = 1361.0         # mean solar constant, W/m2
RE = 6371.0         # Earth radius, km
MU = 398600.4418    # km3/s2
J2 = 1.08263e-3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_params(path=None):
    with open(path or os.path.join(ROOT, "design", "params.json")) as f:
        return json.load(f)


# ----------------------------------------------------------------- orbit
def period_s(alt_km):
    a = RE + alt_km
    return 2 * math.pi * math.sqrt(a ** 3 / MU)


def sso_inclination(alt_km):
    """Inclination that makes the orbit plane precess once a year (J2)."""
    a = RE + alt_km
    n = math.sqrt(MU / a ** 3)
    node_rate = 2 * math.pi / (365.2422 * 86400)
    return math.degrees(math.acos(-node_rate / (1.5 * J2 * (RE / a) ** 2 * n)))


def sun_declination(day):
    return 23.44 * math.sin(2 * math.pi * (day - 80) / 365.25)


def beta_deg(day, alt_km, ltan_h):
    """Angle between the Sun and the orbit plane for a sun-synchronous orbit."""
    i = math.radians(sso_inclination(alt_km))
    d = math.radians(sun_declination(day))
    u = math.radians((ltan_h - 12.0) * 15.0)
    return math.degrees(math.asin(math.cos(d) * math.sin(i) * math.sin(u) + math.sin(d) * math.cos(i)))


def eclipse_fraction(beta, alt_km):
    """Fraction of the orbit in Earth's shadow (cylindrical shadow)."""
    a = RE + alt_km
    b = math.radians(abs(beta))
    if b >= math.asin(RE / a):
        return 0.0
    return math.acos(math.sqrt(1 - (RE / a) ** 2) / math.cos(b)) / math.pi


def eclipse_year(alt_km, ltan_h):
    T = period_s(alt_km) / 60
    rows = []
    for day in range(366):
        b = beta_deg(day, alt_km, ltan_h)
        rows.append((day, b, eclipse_fraction(b, alt_km) * T))
    return rows


def earth_view(alt_km, tilt_deg):
    """View factor from one face of a flat plate to Earth.

    tilt = angle between the face normal and the direction to Earth's centre.
    0 = face-on, 90 = edge-on.
    """
    H = (RE + alt_km) / RE
    lam = math.radians(tilt_deg)
    phi = math.asin(1 / H)
    if lam <= math.pi / 2 - phi:
        return math.cos(lam) / H ** 2
    if lam >= math.pi / 2 + phi:
        return 0.0
    x = math.sqrt(H * H - 1)
    y = -x / math.tan(lam) if abs(math.cos(lam)) > 1e-12 else 0.0
    y = max(-1.0, min(1.0, y))
    s = math.sqrt(1 - y * y)
    return ((math.cos(lam) * math.acos(y) - x * math.sin(lam) * s) / (math.pi * H * H)
            + math.atan(math.sin(lam) * s / x) / math.pi)


def density(alt_km):
    """Exponential atmosphere, moderate solar activity (Vallado, table 8-4)."""
    table = [(150, 2.070e-9, 22.523), (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105),
             (250, 7.248e-11, 45.546), (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298),
             (400, 3.725e-12, 58.515), (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822),
             (600, 1.454e-13, 71.835), (700, 3.614e-14, 88.667)]
    row = table[0]
    for r in table:
        if alt_km >= r[0]:
            row = r
    return row[1] * math.exp(-(alt_km - row[0]) / row[2])


def decay_years(alt_km, cd_a_over_m, activity=1.0, floor_km=180.0):
    """Years for a circular orbit to decay to floor_km. activity scales density."""
    h, t, dt = alt_km, 0.0, 6 * 3600.0
    while h > floor_km and t < 60 * 3.156e7:
        a = (RE + h) * 1e3
        rate = math.sqrt(MU * 1e9 * a) * density(h) * activity * cd_a_over_m   # m/s
        h -= rate * dt / 1e3
        t += dt
    return t / 3.156e7


# ------------------------------------------------------------- radiator
def q_net(Ts, eps, env, fin, view):
    """Net heat leaving 1 m2 of two-sided panel at surface temperature Ts (K)."""
    return 2 * eps * fin * view * SIG * Ts ** 4 - env


def area_needed(Q, eps, env, fin=0.92, view=0.95, t_cold=45.0, t_hot=60.0, drop=4.0, n=400):
    """Panel area that cools a coolant stream from t_hot to t_cold while rejecting Q watts."""
    T = t_cold + (np.arange(n) + 0.5) * (t_hot - t_cold) / n + 273.15 - drop
    return float(Q / n * np.sum(1.0 / q_net(T, eps, env, fin, view)))


def capacity(A, eps, env, **kw):
    """Watts a given area rejects under the same coolant temperatures."""
    return A / area_needed(1.0, eps, env, **kw)


def fin_efficiency(pitch, k, t, saddle, eps, T=318.0):
    """Efficiency of a sheet between heat pipes radiating from both faces."""
    h = 4 * eps * SIG * T ** 3
    m = math.sqrt(2 * h / (k * t))
    L = max((pitch - saddle) / 2, 1e-9)
    eta = math.tanh(m * L) / (m * L)
    return (saddle + (pitch - saddle) * eta) / pitch


def panel_trade(P):
    R = P["ref"]
    out = {}
    for name, o in R["panel_options"].items():
        if name.startswith("_"):
            continue
        rows, best = [], None
        for pitch_mm in range(40, 261, 10):
            p = pitch_mm / 1000
            eta = fin_efficiency(p, o["k"], o["t_mm"] / 1000, o["saddle_m"], R["eps_new"])
            mass = o["rho"] * o["t_mm"] / 1000 + 2 * o["coat_kg_m2"] + o["pipe_kg_m"] / p + o["overhead"]
            rows.append([pitch_mm, round(eta, 4), round(mass, 3)])
            if eta >= R["fin_eff"]:
                best = [pitch_mm, round(eta, 4), round(mass, 3)]
        out[name] = {"rows": rows, "pick": best, "target": o["target"],
                     "sheet": round(o["rho"] * o["t_mm"] / 1000, 3), "coat": 2 * o["coat_kg_m2"],
                     "overhead": o["overhead"], "pipe_kg_m": o["pipe_kg_m"]}
    return out


def ref_env(R, alt, bmin, alpha, eps, eir, albedo="avg", F=None, A=330.0, sunlit=True):
    """Heat absorbed by the reference radiator, W per m2 of panel, term by term."""
    Fn = earth_view(alt, 0) if F is None else F
    inc = R["albedo"] * S0 * Fn * math.cos(math.radians(bmin))
    edge_area = 2 * (A / 2 / R["radiator_width_m"]) * R["edge_thickness_m"]
    t = {"Earth infrared": eps * Fn * eir}
    if sunlit:
        t["Sunlight reflected by Earth"] = alpha * inc * (1 / math.pi if albedo == "avg" else 1.0 if albedo == "peak" else 0.0)
        t["Direct Sun, pointing error"] = alpha * S0 * math.sin(math.radians(R["pointing_deg"]))
        t["Scatter off the solar array"] = alpha * R["array_reflect"] * S0 * R["array_scatter_view"]
        t["Sunward edges"] = alpha * S0 * edge_area / A
        t["Width of the Sun's disc"] = 2 * alpha * S0 * 2 * math.radians(0.266) / (3 * math.pi)
    t["Moon, stars, deep space"] = 0.01
    return t


def ref_design(P):
    R = P["ref"]
    alt = R["altitude_km"]
    Q = (R["compute_kw"] + sum(R["housekeeping_kw"].values())) * 1e3
    Fn, Fe = earth_view(alt, 0), earth_view(alt, 90)
    year = eclipse_year(alt, R["ltan_h"])
    bmin = min(abs(b) for _, b, _ in year)
    bmax = max(abs(b) for _, b, _ in year)
    T_orb = period_s(alt)
    kw = dict(fin=R["fin_eff"], view=R["view"], t_cold=R["coolant_in_c"], t_hot=R["coolant_out_c"], drop=R["surface_drop_k"])
    en, ea, an, aa = R["eps_new"], R["eps_aged"], R["alpha_new"], R["alpha_aged"]
    mean, hot = R["earth_ir_mean"], R["earth_ir_hot"]

    def total(alpha, eps, eir, albedo="avg", F=None, A=330.0, sunlit=True):
        return sum(ref_env(R, alt, bmin, alpha, eps, eir, albedo, F, A, sunlit).values())

    # sizing bridge: start ideal, add one real-world effect at a time
    hot_terms = ref_env(R, alt, bmin, aa, ea, hot)
    alb = hot_terms["Sunlight reflected by Earth"]
    rest = sum(v for k, v in hot_terms.items() if k not in ("Earth infrared", "Sunlight reflected by Earth"))
    a1 = area_needed(Q, en, en * Fn * mean + 10, **kw)
    a2 = area_needed(Q, ea, ea * Fn * mean + 10, **kw)
    a3 = area_needed(Q, ea, ea * Fn * hot + 10, **kw)
    a4 = area_needed(Q, ea, ea * Fn * hot + alb, **kw)
    a5 = area_needed(Q, ea, ea * Fn * hot + alb + rest, **kw)
    a6 = a5 / (1 - R["pipes_lost"])
    a7 = a6 * (1 + R["margin"])
    A = math.ceil(a7 / 10) * 10
    bridge = [["New coating, mean Earth, perfect pointing", a1],
              ["Coating emits less with age", a2 - a1],
              ["Hot Earth below", a3 - a2],
              ["Aged coating absorbs more reflected sunlight", a4 - a3],
              ["Pointing error, stray and edge sunlight", a5 - a4],
              ["3% of heat pipes lost", a6 - a5],
              ["10% margin for model error", a7 - a6],
              ["Rounding", A - a7]]

    env_hot = total(aa, ea, hot, A=A)
    env_new_hot = total(an, en, hot, A=A)
    env_typ = en * Fn * mean + total(an, en, 0, A=A) - 0  # new coating, mean Earth
    env_peak = total(aa, ea, hot, albedo="peak", A=A)
    gains = []
    tn, ta = ref_env(R, alt, bmin, an, en, hot, A=A), ref_env(R, alt, bmin, aa, ea, hot, A=A)
    for k in tn:
        gains.append([k, tn[k] * A / 1e3, ta[k] * A / 1e3])
    peak_extra = [(ref_env(R, alt, bmin, a_, e_, hot, "peak", A=A)["Sunlight reflected by Earth"]
                   - ref_env(R, alt, bmin, a_, e_, hot, A=A)["Sunlight reflected by Earth"]) * A / 1e3
                  for a_, e_ in ((an, en), (aa, ea))]

    A_eff = A * (1 - R["pipes_lost"])
    cap = {
        "design_case": capacity(A_eff, ea, env_hot, **kw),
        "all_margin_used": capacity(A_eff / (1 + R["margin"]), ea, env_hot, **kw),
        "new_typical": capacity(A, en, env_typ, **kw),
        "aged_albedo_peak": capacity(A_eff, ea, env_peak, **kw),
    }
    # relief attitude: radiator edge-on to Earth (both faces see Fe) instead of face-on
    env_edge = total(aa, ea, hot, F=2 * Fe, A=A)
    cap["aged_edge_on_to_earth"] = capacity(A_eff, ea, env_edge, **kw)
    kw_up = dict(kw, t_cold=kw["t_cold"] + 1, t_hot=kw["t_hot"] + 1)
    per_deg = capacity(A_eff, ea, env_hot, **kw_up) / cap["design_case"] - 1

    # how cold the loop runs when new: shift both coolant temperatures until 200 kW balances
    lo, hi = -40.0, 0.0
    for _ in range(40):
        mid = (lo + hi) / 2
        k2 = dict(kw, t_cold=kw["t_cold"] + mid, t_hot=kw["t_hot"] + mid)
        if capacity(A, en, env_typ, **k2) < Q:
            lo = mid
        else:
            hi = mid
    cooler_when_new = mid

    # drag in the two flight attitudes
    v = math.sqrt(MU / (RE + alt)) * 1e3
    rho = density(alt)
    span_r = 2 * A / 2 / R["radiator_width_m"] + R["bus_m"]
    arr_area = (R["compute_kw"] + sum(R["housekeeping_kw"].values())) / R["array_eol_fraction"] * 1e3 / R["array_w_m2"]
    arr_len = arr_area / 2 / R["array_height_m"]
    span_a = 2 * (arr_len + 1.5) + R["bus_m"]

    def drag(area):
        F = 0.5 * rho * v * v * R["drag_cd"] * area
        return F, F * 3.156e7   # N, N s per year

    edge_only = span_r * R["edge_thickness_m"] + span_a * 0.02 + R["bus_m"] ** 2
    drag_face = drag(A + R["bus_m"] ** 2)
    drag_edge = drag(edge_only)

    builds = {}
    for name, b in R["builds"].items():
        arr = arr_area * R["array_w_m2"] / b["array_w_kg"]
        rad = A * b["radiator_kg_m2"]
        cbe = b["computer_kg"] + arr + rad + b["bus_other_kg"]
        tot = cbe * (1 + R["mass_margin"])
        builds[name] = {"Computer": b["computer_kg"], "Solar array": arr, "Radiator": rad,
                        "Bus and everything else": b["bus_other_kg"], "Margin": tot - cbe,
                        "total": tot, "kw_per_t": R["compute_kw"] / tot * 1e3,
                        "noncompute": tot - b["computer_kg"]}
    m = builds["Design"]["total"]
    prop_per_yr = {k: d[1] / (R["thruster_isp_s"] * 9.80665) for k, d in (("face", drag_face), ("edge", drag_edge))}

    # shielding trades: what the Sun adds, what a visor would save, and why the radiator does not hide behind the array
    direct = sum(ta[k] for k in ("Direct Sun, pointing error", "Sunward edges", "Width of the Sun's disc"))      # W/m2 of panel, year 7
    a_shaded = area_needed(Q, ea, env_hot - direct, **kw) / (1 - R["pipes_lost"]) * (1 + R["margin"])
    wing, wid = A / 2 / R["radiator_width_m"], R["radiator_width_m"]
    visor_w = 2 * wid * math.tan(math.radians(R["pointing_deg"]))
    back = 0.85 * SIG * (R["array_temp_c"] + 273.15) ** 4
    F_back = view_factor([0, 0, 0], [0, -wid, 0], [wing, 0, 0], [0, 0, 0], [arr_len, 0, 0], [0, 0, R["array_height_m"] / 2], n=30)
    shield = {"direct_kw": direct * A / 1e3, "area_shaded": a_shaded, "area_saved": a7 - a_shaded, "visor_width_m": visor_w,
              "visor_area_m2": 2 * wing * visor_w, "point5_kw": aa * S0 * math.sin(math.radians(5)) * A / 1e3,
              "point10_kw": aa * S0 * math.sin(math.radians(10)) * A / 1e3, "array_back_w_m2": back, "F_back": F_back,
              "behind_array_kw": 2 * ea * back * F_back * A / 1e3, "surface_m2": 2 * A}

    # hot-chip variant: hotter coolant, radiator edge-on to Earth
    H = R["hot"]
    env_he = total(aa, ea, hot, F=2 * Fe, A=A)
    kw_h = dict(kw, t_cold=H["coolant_in_c"], t_hot=H["coolant_in_c"] + 15)
    a_h = area_needed(Q, ea, env_he, **kw_h) / (1 - R["pipes_lost"]) * (1 + R["margin"])
    A_h = math.ceil(a_h / 10) * 10
    grid = []
    for tc in (45, 55, 65, 75):
        k2 = dict(kw, t_cold=tc, t_hot=tc + 15)
        grid.append([tc] + [area_needed(Q, ea, e_, **k2) / (1 - R["pipes_lost"]) * (1 + R["margin"]) for e_ in (env_hot, env_he)])
    bd = R["builds"]["Design"]
    extra_prop = (prop_per_yr["face"] - prop_per_yr["edge"]) * R["life_years"]
    arr = arr_area * R["array_w_m2"] / bd["array_w_kg"]
    rad_h = A_h * bd["radiator_kg_m2"]
    cbe = bd["computer_kg"] + arr + rad_h + bd["bus_other_kg"] + extra_prop
    tot = cbe * (1 + R["mass_margin"])
    builds["Hot-chip"] = {"Computer": bd["computer_kg"], "Solar array": arr, "Radiator": rad_h,
                          "Bus and everything else": bd["bus_other_kg"] + extra_prop, "Margin": tot - cbe,
                          "total": tot, "kw_per_t": R["compute_kw"] / tot * 1e3, "noncompute": tot - bd["computer_kg"]}
    hotv = {"coolant_in_c": H["coolant_in_c"], "area": A_h, "required": a_h, "wing_len": A_h / 2 / R["radiator_width_m"],
            "env": env_he, "capacity_kw": capacity(A_h * (1 - R["pipes_lost"]), ea, env_he, **kw_h) / 1e3,
            "flux": Q / A_h, "extra_prop_kg": extra_prop, "grid": grid,
            "per_starship": [int(t * 1e3 // tot) for t in P["econ"]["starship_payload_t"]]}
    # orbital demonstrator for the proof ladder
    Dm = R["demo"]
    Qd = (Dm["compute_kw"] + Dm["housekeeping_kw"]) * 1e3
    demo = {"compute_kw": Dm["compute_kw"], "load_kw": Qd / 1e3,
            "radiator_m2": area_needed(Qd, ea, env_hot, **kw) / (1 - R["pipes_lost"]) * (1 + R["margin"]),
            "array_m2": Qd / R["array_eol_fraction"] / R["array_w_m2"]}

    max_ecl = max(e for _, _, e in year)
    days = [d for d, _, e in year if e > 0]
    return {
        "hot": hotv, "demo": demo,
        "Q_kw": Q / 1e3, "compute_kw": R["compute_kw"], "housekeeping_kw": R["housekeeping_kw"],
        "orbit": {"inclination": sso_inclination(alt), "period_min": T_orb / 60, "beta_min": bmin, "beta_max": bmax,
                  "beta_star": math.degrees(math.asin(RE / (RE + alt))), "eclipse_days": len(days),
                  "eclipse_first": days[0], "eclipse_last": days[-1], "eclipse_max_min": max_ecl,
                  "sunlit_fraction": 1 - sum(e for _, _, e in year) / (366 * T_orb / 60),
                  "F_face": Fn, "F_edge": Fe, "speed_m_s": v, "density": rho,
                  "year": [[d, round(b, 2), round(e, 2)] for d, b, e in year if d % 3 == 0 or e > 0]},
        "radiator": {"area": A, "wing_len": A / 2 / R["radiator_width_m"], "width": R["radiator_width_m"], "span": span_r,
                     "bridge": bridge, "required": a7, "env_hot": env_hot, "env_typ": env_typ,
                     "absorbed_kw": env_hot * A / 1e3, "radiated_kw": Q / 1e3 + env_hot * A / 1e3,
                     "gains": gains, "gains_total": [sum(g[1] for g in gains), sum(g[2] for g in gains)],
                     "peak_extra": peak_extra, "capacity_kw": {k: c / 1e3 for k, c in cap.items()},
                     "per_deg": per_deg, "cooler_when_new": cooler_when_new,
                     "flux_design": Q / A, "flux_new": cap["new_typical"] / A,
                     "pipes": round(A / 2 / R["radiator_width_m"] / R["heat_pipe_pitch_m"]) * 2 * 2,
                     "edge_area": 2 * (A / 2 / R["radiator_width_m"]) * R["edge_thickness_m"],
                     "margin_deg": math.log(1 + R["margin"]) / math.log(1 + per_deg)},
        "array": {"area": arr_area, "wing_len": arr_len, "height": R["array_height_m"], "span": span_a,
                  "bol_kw": arr_area * R["array_w_m2"] / 1e3, "eol_kw": arr_area * R["array_w_m2"] * R["array_eol_fraction"] / 1e3,
                  "sun_kw": S0 * arr_area / 1e3, "reflected_kw": R["array_reflect"] * S0 * arr_area / 1e3,
                  "heat_kw": (1 - R["array_reflect"]) * S0 * arr_area / 1e3 - Q / 1e3},
        "loop": {"flow_kg_s": Q / (R["coolant_cp_kj"] * 1e3 * (R["coolant_out_c"] - R["coolant_in_c"])),
                 "battery_kwh": 2 * R["idle_kw"] * max_ecl / 60},
        "shield": shield,
        "drag": {"face_mN": drag_face[0] * 1e3, "edge_mN": drag_edge[0] * 1e3,
                 "face_dv": drag_face[1] / m, "edge_dv": drag_edge[1] / m,
                 "face_prop_kg_yr": prop_per_yr["face"], "edge_prop_kg_yr": prop_per_yr["edge"]},
        "builds": builds,
        "per_starship": [int(R_t * 1e3 // m) for R_t in P["econ"]["starship_payload_t"]],
    }


def ref_transient(P, D, orbits=3, dt=5.0):
    """Coolant temperature through the worst orbit of the year (one lumped node)."""
    R = P["ref"]
    alt, T = R["altitude_km"], period_s(R["altitude_km"])
    bmin = D["orbit"]["beta_min"]
    A_eff = D["radiator"]["area"] * (1 - R["pipes_lost"])
    C = R["thermal_mass_mj_k"] * 1e6
    half = D["orbit"]["eclipse_max_min"] * 60 / 2
    Q, idle = D["Q_kw"] * 1e3, R["idle_kw"] * 1e3
    span = R["coolant_out_c"] - R["coolant_in_c"]
    out = {}
    for label, area in (("Margin intact", A_eff), ("All margin used", A_eff / (1 + R["margin"]))):
        Tc, rows = float(R["coolant_in_c"]), []
        for k in range(int(orbits * T / dt)):
            t = k * dt
            ph = (t % T) / T                      # 0 = closest to the Sun side
            ecl = abs(ph - 0.5) * T < half
            cosang = max(0.0, math.cos(2 * math.pi * ph))
            terms = ref_env(R, alt, bmin, R["alpha_aged"], R["eps_aged"], R["earth_ir_hot"], "peak",
                            A=D["radiator"]["area"], sunlit=not ecl)
            env = sum(terms.values()) - terms.get("Sunlight reflected by Earth", 0) * (1 - cosang)
            load = idle if ecl else Q
            Ts = Tc + (span / 2 if not ecl else span * idle / Q / 2) - R["surface_drop_k"] + 273.15
            rej = area * q_net(Ts, R["eps_aged"], env, R["fin_eff"], R["view"])
            if Tc <= R["bypass_min_inlet_c"] and rej > load:   # bypass valve holds the loop warm
                rej = load
            Tc += (load - rej) * dt / C
            if k % 12 == 0:
                rows.append([round(t / 60, 2), round(Tc, 2), round(load / 1e3, 1), round(env * D["radiator"]["area"] / 1e3, 1)])
        last = [r for r in rows if r[0] >= (orbits - 1) * T / 60]
        out[label] = {"rows": last, "max": max(r[1] for r in last), "min": min(r[1] for r in last)}
    return out


def ref_montecarlo(P, D, n=40000, seed=11):
    """Does 330 m2 still hold 200 kW at 45 deg C if several inputs are off at once?"""
    R = P["ref"]
    rng = np.random.default_rng(seed)
    alt, bmin, A = R["altitude_km"], D["orbit"]["beta_min"], D["radiator"]["area"]
    Fn, Fe = D["orbit"]["F_face"], D["orbit"]["F_edge"]
    inputs = {
        "Emissivity at year 7": np.clip(rng.normal(R["eps_aged"], 0.015, n), 0.80, 0.93),
        "Solar absorptance at year 7": rng.uniform(0.20, 0.40, n),
        "Fin efficiency": np.clip(rng.normal(R["fin_eff"], 0.02, n), 0.80, 0.98),
        "View to space": np.clip(rng.normal(R["view"], 0.015, n), 0.88, 1.0),
        "Earth infrared, W/m2": rng.uniform(R["earth_ir_mean"], 265, n),
        "Pointing error, deg": np.abs(rng.normal(0, 1.0, n)) + 0.5,
        "Coolant-to-surface drop, K": np.clip(rng.normal(R["surface_drop_k"], 1.0, n), 1.5, 8),
        "Heat pipes lost": rng.uniform(0.0, 0.05, n),
        "Model error multiplier": rng.normal(1.0, 0.04, n),
    }
    eps, alpha, fin, view, eir, point, drop, lost, model = inputs.values()
    inc = R["albedo"] * S0 * Fn * math.cos(math.radians(bmin))
    env = (eps * Fn * eir + alpha * inc / math.pi + alpha * S0 * np.sin(np.radians(point))
           + alpha * R["array_reflect"] * S0 * R["array_scatter_view"]
           + alpha * S0 * D["radiator"]["edge_area"] / A + 2 * alpha * S0 * 2 * math.radians(0.266) / (3 * math.pi))
    nT = 60
    grid = R["coolant_in_c"] + (np.arange(nT) + 0.5) * (R["coolant_out_c"] - R["coolant_in_c"]) / nT + 273.15
    Ts = grid[None, :] - drop[:, None]
    q = 2 * (eps * fin * view)[:, None] * SIG * Ts ** 4 - env[:, None]
    cap = model * A * (1 - lost) / np.mean(1.0 / q, axis=1) / 1e3
    need = D["Q_kw"]
    short = cap < need
    hist, edges = np.histogram(cap, bins=40, range=(170, 290))
    # which input matters most: rank correlation with capacity
    rank = lambda x: np.argsort(np.argsort(x))
    sens = sorted(((k, float(np.corrcoef(rank(v), rank(cap))[0, 1])) for k, v in inputs.items()), key=lambda s: -abs(s[1]))
    per_deg = D["radiator"]["per_deg"]
    over = np.log(need / cap[short]) / math.log(1 + per_deg) if short.any() else np.array([0.0])
    return {"n": n, "p5": float(np.percentile(cap, 5)), "p50": float(np.percentile(cap, 50)), "p95": float(np.percentile(cap, 95)),
            "p01": float(np.percentile(cap, 0.1)), "min": float(cap.min()),
            "prob_short": float(short.mean()), "throttle_p50": float(np.median(1 - cap[short] / need)) if short.any() else 0.0,
            "throttle_worst": float((1 - cap / need).max()), "overtemp_worst_c": float(over.max()),
            "hist": [[round(float(edges[i]), 1), int(hist[i])] for i in range(len(hist))], "sensitivity": sens}


def ref_power_life(P, D):
    """Array output against load across the design life, with the yearly Sun-distance swing."""
    R = P["ref"]
    bol, need, yrs = D["array"]["bol_kw"], D["Q_kw"], R["life_years"]
    rate = 1 - R["array_eol_fraction"] ** (1 / yrs)
    rows, energy, full = [], 0.0, 0.0
    for m in range(yrs * 12 + 1):
        t = m / 12
        season = 1 + 0.0334 * math.cos(2 * math.pi * (t - 0.01))     # perihelion in early January
        p = bol * (1 - rate) ** t * season
        avail = min(1.0, (p - (need - R["compute_kw"])) / R["compute_kw"])
        rows.append([round(t, 3), round(p, 1), round(avail, 4)])
        energy += avail
        full += 1
    return {"rows": rows, "fade_per_year": rate, "life_avail": energy / full,
            "worst_avail": min(r[2] for r in rows), "eol_july_kw": bol * (1 - rate) ** (yrs - 0.5) * (1 - 0.0334)}


# ------------------------------------------------------------ economics
def econ(P, D):
    E, R = P["econ"], P["ref"]
    G = E["ground_off_rack_per_kw"] / E["facility_life_years"] + E["ground_running_per_kw_yr"]
    life, kw = R["life_years"], R["compute_kw"]
    pen = E["idle_penalty"] * E["rack_price_usd"]

    def budget(g=G, t=life):
        return g * t * kw - pen

    def launch_max(build, mass, noncomp, g=G, t=life):
        return (budget(g, t) - build * noncomp) / mass

    d = D["builds"]["Design"]
    m, nc = d["total"], d["noncompute"]
    b_t = E["build_target_per_kg"]
    today = [(nc * E["build_today_per_kg"] + m * L + pen) for L in E["launch_today_per_kg"]]
    ground = G * life * kw
    sens = [["Design: 7-year life", launch_max(b_t, m, nc)]]
    for t in (5, 10):
        sens.append([f"{t}-year life", launch_max(b_t, m, nc, t=t)])
    g50 = E["ground_off_rack_per_kw"] * 1.5 / E["facility_life_years"] + E["ground_running_per_kw_yr"]
    sens.append(["Ground build cost up 50%", launch_max(b_t, m, nc, g=g50)])
    for name in ("Stretch", "Proven parts"):
        bb = D["builds"][name]
        sens.append([f"{name} mass, {bb['total'] / 1e3:.1f} t", launch_max(b_t, bb["total"], bb["noncompute"])])
    sens.append(["Build at $1,000/kg", launch_max(1000, m, nc)])
    sens.append(["Build at $300/kg", launch_max(300, m, nc)])
    grid = [[b, [round(launch_max(b, bb["total"], bb["noncompute"]), 1) for bb in D["builds"].values()]]
            for b in range(100, 1101, 50)]
    # one gigawatt of compute, two variants
    lr = math.log2(E["learning_rate"])
    first = b_t / E["learning_anchor_units"] ** lr
    gw = {}
    n = math.ceil(E["gw"] * 1e6 / kw)
    for name in ("Design", "Hot-chip"):
        bb = D["builds"][name]
        per = [int(t * 1e3 // bb["total"]) for t in E["starship_payload_t"]]
        Lb = launch_max(b_t, bb["total"], bb["noncompute"])
        avg_build = first * n ** lr / (1 + lr)
        flights = [math.ceil(n / x) for x in per][::-1]
        gw[name] = {"sats": n, "mass_t": n * bb["total"] / 1e3, "flights": flights,
                    "chips_bn": n * E["rack_price_usd"] / 1e9,
                    "ground_bn": n * G * life * kw / 1e9,
                    "today_bn": [n * (E["build_today_per_kg"] * bb["noncompute"] + L * bb["total"] + pen) / 1e9 for L in E["launch_today_per_kg"]],
                    "breakeven_L": Lb, "target_bn": n * (b_t * bb["noncompute"] + Lb * bb["total"] + pen) / 1e9,
                    "learning_bn": n * (avg_build * bb["noncompute"] + Lb * bb["total"] + pen) / 1e9,
                    "years_production": n / E["starlink_per_year"],
                    "years_launch": [max(flights) / r for r in E["launch_rates"]]}
    learning = {"first": first, "avg": first * n ** lr / (1 + lr),
                "rows": [[u, first * u ** lr] for u in (1, 10, 100, 1000, 2000, n, 10000, 50000)]}
    N = E["fleet_sats"]
    flights = [math.ceil(N / n) for n in D["per_starship"]]
    return {"G": G, "budget": budget(), "penalty": pen, "ground_7yr": ground,
            "launch_breakeven": launch_max(b_t, m, nc), "hw_at_target": b_t * nc, "launch_at_breakeven": launch_max(b_t, m, nc) * m,
            "starship_flight_breakeven": [launch_max(b_t, m, nc) * t * 1e3 for t in E["starship_payload_t"]],
            "gw": gw, "learning": learning,
            "today": today, "today_per_kg": [E["starship_contract_usd"] / (t * 1e3) for t in E["starship_payload_t"]][::-1],
            "sensitivity": sens, "grid": grid, "builds": list(D["builds"].keys()),
            "fleet": {"sats": N, "mw": N * kw / 1e3, "mass_t": N * m / 1e3, "flights": flights[::-1],
                      "ground_bn": N * ground / 1e9, "orbit_today_bn": [N * t / 1e9 for t in today],
                      "orbit_target_bn": N * (b_t * nc + launch_max(b_t, m, nc) * m + pen) / 1e9,
                      "chips_bn": N * E["rack_price_usd"] / 1e9,
                      "colossus2_sats": math.ceil(E["colossus2_mw"] * 1e3 / kw)}}


def interp_log(knots, year):
    if year <= knots[0][0]:
        return knots[0][1]
    for (y0, v0), (y1, v1) in zip(knots, knots[1:]):
        if year <= y1:
            f = (year - y0) / (y1 - y0)
            return math.exp(math.log(v0) + f * (math.log(v1) - math.log(v0)))
    return knots[-1][1]


def forward_cost(P, year, launch, build, mass, ground, life=None):
    """Non-chip cost per kW of compute per year of service: (orbit, ground)."""
    F, E, R = P["forward"], P["econ"], P["ref"]
    life = life or R["life_years"]
    kw = R["compute_kw"]
    M = interp_log(F["kg_per_kw"][mass], year) * kw
    b = interp_log(F["build_per_kg"][build], year)
    L = interp_log(F["launch_per_kg"][launch], year)
    pen = E["idle_penalty"] * E["rack_price_usd"]
    orbit = (b * F["noncompute_fraction"] * M + L * M + pen) / (kw * life)
    g = interp_log(F["ground_off_rack"][ground], year) / E["facility_life_years"] + E["ground_running_per_kw_yr"]
    return orbit, g


def forward(P):
    F = P["forward"]
    y0, y1 = F["years"]
    years = list(range(y0, y1 + 1))
    combos = []
    for la in F["launch_per_kg"]:
        for bu in F["build_per_kg"]:
            for ma in F["kg_per_kw"]:
                for gr in F["ground_off_rack"]:
                    cross = None
                    for y in years:
                        o, g = forward_cost(P, y, la, bu, ma, gr)
                        if o <= g:
                            cross = y
                            break
                    combos.append([la, bu, ma, gr, cross])
    curves = {grp: {name: [round(interp_log(k, y), 1) for y in years] for name, k in F[grp].items()}
              for grp in ("launch_per_kg", "build_per_kg", "kg_per_kw", "ground_off_rack")}
    crossed = [c[4] for c in combos if c[4]]
    return {"years": years, "curves": curves, "combos": combos,
            "share_crossing": len(crossed) / len(combos), "earliest": min(crossed), "median": int(np.median(crossed))}


# ----------------------------------------------------------- pathfinder
def view_factor(c1, u1, v1, c2, u2, v2, n=18, box=None):
    """Diffuse view factor between two rectangles by midpoint sampling.

    Rectangle = corner c + s*u + t*v. The face normal is u x v.
    box = (xmin, xmax, ymin, ymax): rays crossing this prism (any z) are blocked.
    """
    c1, u1, v1, c2, u2, v2 = (np.asarray(a, float) for a in (c1, u1, v1, c2, u2, v2))
    s = (np.arange(n) + 0.5) / n
    g = np.array([(a, b) for a in s for b in s])
    p1 = c1 + g[:, :1] * u1 + g[:, 1:] * v1
    p2 = c2 + g[:, :1] * u2 + g[:, 1:] * v2
    n1 = np.cross(u1, v1); n1 /= np.linalg.norm(n1)
    n2 = np.cross(u2, v2); A2 = np.linalg.norm(n2); n2 /= A2
    d = p2[None, :, :] - p1[:, None, :]
    r2 = np.sum(d * d, axis=2)
    c_1 = np.clip(d @ n1, 0, None)
    c_2 = np.clip(-(d @ n2), 0, None)
    k = c_1 * c_2 / (math.pi * r2 * r2)
    if box is not None:
        xmin, xmax, ymin, ymax = box
        o, dd = p1[:, None, :2], d[:, :, :2]
        with np.errstate(divide="ignore", invalid="ignore"):
            tx1, tx2 = (xmin - o[..., 0]) / dd[..., 0], (xmax - o[..., 0]) / dd[..., 0]
            ty1, ty2 = (ymin - o[..., 1]) / dd[..., 1], (ymax - o[..., 1]) / dd[..., 1]
        tmin = np.maximum(np.minimum(tx1, tx2), np.minimum(ty1, ty2))
        tmax = np.minimum(np.maximum(tx1, tx2), np.maximum(ty1, ty2))
        hit = (tmax > np.maximum(tmin, 1e-3)) & (tmin < 0.999)
        k = np.where(hit, 0.0, k)
    return float(np.mean(np.sum(k, axis=1)) * A2 / (n * n))


def pf_geometry(P):
    """View factors for the deployed fin: a tail in the plane z = -L/2, pointing away from the Sun."""
    F = P["pf"]
    hx, hy = F["body_mm"][0] / 2e3, F["body_mm"][1] / 2e3
    w, L = F["fin_mm"][0] / 1e3, F["fin_mm"][1] / 1e3
    pw = F["panel_mm"][0] / 1e3
    box = (-hx + 1e-4, hx - 1e-4, -hy + 1e-4, hy - 1e-4)
    fin_in = ([-w / 2, -hy, -L / 2], [0, -L, 0], [w, 0, 0])     # module face, normal +Z
    wing_l = ([-hx, hy, -L / 2], [0, 0, L], [-2 * pw, 0, 0])    # back of the -X wing, normal -Y
    wing_r = ([hx, hy, -L / 2], [2 * pw, 0, 0], [0, 0, L])      # back of the +X wing, normal -Y
    close = ([-w / 2, -hy, -L / 2], [w, 0, 0], [0, 0, L])       # bus face behind the fin, normal -Y
    return {"area": w * L,
            "F_in_wing": view_factor(*fin_in, *wing_l, box=box) + view_factor(*fin_in, *wing_r, box=box),
            "F_in_closeout": view_factor(*fin_in, *close, n=26)}


def pf_env(P, G, attitude="edge", sunlit=True, eir="mean", beta=22.0, alpha=None, sun_tilt=0.0):
    """Heat absorbed by the pathfinder fin, W per m2 of panel (both faces).

    sun_tilt = degrees the Sun sits off the fin plane (lights the outer face at a grazing angle).
    """
    F = P["pf"]
    alt = F["altitude_km"]
    Fn, Fe = earth_view(alt, 0), earth_view(alt, 90)
    Fearth = 2 * Fe if attitude == "edge" else Fn
    eps, alpha = F["fin_eps"], F["fin_alpha"] if alpha is None else alpha
    t = {"Earth infrared": eps * Fearth * F["earth_ir"][eir]}
    if sunlit:
        t["Sunlight reflected by Earth"] = alpha * F["albedo"] * S0 * Fearth * math.cos(math.radians(beta)) / math.pi
        Tw = F["wing_temp_c"] + 273.15
        t["Warm back of the solar wings"] = eps * F["wing_back_eps"] * SIG * Tw ** 4 * G["F_in_wing"]
        t["Direct Sun at grazing angle"] = alpha * S0 * math.sin(math.radians(sun_tilt))
    t["Bus face behind the fin"] = eps * F["closeout_eps"] * SIG * 293.0 ** 4 * G["F_in_closeout"]
    return t


def pf_view(P, G):
    """Share of the fin's own emission that leaves for good (both faces averaged)."""
    F = P["pf"]
    return 1 - (G["F_in_wing"] + F["closeout_diffuse"] * G["F_in_closeout"]) / 2


def fin2d(P, G, powers, env, n=(21, 44), eps=None, iters=20000):
    """Steady temperature field of the fin plate: conduction in the sheet, radiation off both faces."""
    F = P["pf"]
    w, L, t = (v / 1e3 for v in F["fin_mm"])
    nx, nz = n
    dx, dz = w / nx, L / nz
    kt = F["fin_k"] * t
    eps = F["fin_eps"] if eps is None else eps
    view = pf_view(P, G)
    q = np.zeros((nx, nz))
    mx, mz = F["module_mm"][0] / 1e3, F["module_mm"][1] / 1e3
    xs, zs = (np.arange(nx) + 0.5) * dx, (np.arange(nz) + 0.5) * dz
    masks = []
    for p, zc in zip(powers, F["module_centres_z_mm"]):
        m = (np.abs(xs - w / 2) <= mx / 2)[:, None] & (np.abs(zs - zc / 1e3) <= mz / 2)[None, :]
        masks.append(m)
        if p > 0:
            q[m] += p / (m.sum() * dx * dz)
    T = np.full((nx, nz), 300.0)
    cx, cz = kt / dx ** 2, kt / dz ** 2
    rad = 2 * eps * view * SIG
    for _ in range(iters):
        Tp = np.pad(T, 1, mode="edge")
        nb = cx * (Tp[:-2, 1:-1] + Tp[2:, 1:-1]) + cz * (Tp[1:-1, :-2] + Tp[1:-1, 2:])
        T = (nb + q + env + 3 * rad * T ** 4) / (2 * cx + 2 * cz + 4 * rad * T ** 3)
    base = [float(T[m].mean()) - 273.15 for m in masks]
    hot = int(np.argmax(powers))
    radiated = float(np.sum(rad * T ** 4) * dx * dz)
    ideal = rad * (base[hot] + 273.15) ** 4 * w * L
    return {"T": np.round(T - 273.15, 1).tolist(), "base": base, "mean": float(T.mean()) - 273.15,
            "min": float(T.min()) - 273.15, "max": float(T.max()) - 273.15, "eta": radiated / ideal,
            "ttp": base[hot] + F["interface_k_per_w"] * max(powers), "radiated": radiated,
            "balance_error": radiated - sum(powers) - env * w * L}


def pf_power(P):
    F = P["pf"]
    sun = F["panels"] * F["cells_per_panel"] * F["cell_w"] * F["hot_derate"] * F["string_losses"] * F["eol_fraction"] * F["pointing_loss"]
    bol = sun / F["eol_fraction"]
    T = period_s(F["altitude_km"]) / 60
    out = {"sun_w": sun, "bol_w": bol, "cells": F["panels"] * F["cells_per_panel"],
           "cell_area_m2": F["panels"] * F["cells_per_panel"] * F["cell_area_cm2"] / 1e4, "orbits": {}}
    cases = [(name, ltan, False) for name, ltan in F["orbits"].items()] + [("Dawn-dusk, outside eclipse season", 18.0, True)]
    for name, ltan, no_ecl in cases:
        yr = eclipse_year(F["altitude_km"], ltan)
        ecl = 0.0 if no_ecl else max(e for _, _, e in yr)
        beta = min(abs(b) for _, b, _ in yr)
        rows = {}
        for mode, pw in F["modes_w"].items():
            warm = min(pw, F["keepwarm_w"])
            e_ecl = (F["bus_w"] + warm / F["dcdc_eff"]) * ecl / 60          # Wh drawn from the battery
            recharge = e_ecl / F["battery_eff"] / ((T - ecl) / 60)          # W while sunlit
            load = F["bus_w"] + pw / F["dcdc_eff"] + recharge
            deficit_wh = max(0.0, load - sun) * (T - ecl) / 60
            rows[mode] = {"load_w": load, "margin": (sun - load) / sun, "dod": (e_ecl + deficit_wh) / F["battery_wh"]}
        out["orbits"][name] = {"eclipse_min": ecl, "beta_min": beta, "period_min": T, "modes": rows,
                               "oap_w": sun * (T - ecl) / T, "eclipse_days": sum(1 for _, _, e in yr if e > 0) if not no_ecl else 0}
    return out


def pf_thermal(P, G):
    F = P["pf"]
    A = G["area"]
    env_e = sum(pf_env(P, G, "edge").values())
    env_f = sum(pf_env(P, G, "face").values())
    cases = {}
    for mode, pw in F["modes_w"].items():
        if mode == "Idle":
            continue
        split = [pw / 2, pw / 2]
        single = [min(pw, 75.0), max(0.0, pw - 75.0)]
        r = {"Split across both modules": fin2d(P, G, split, env_e),
             "One module carries the load": fin2d(P, G, single, env_e),
             "Split, fin face-on to Earth": fin2d(P, G, split, env_f)}
        lo = fin2d(P, G, split, sum(pf_env(P, G, "edge", eir="cold").values()) * 0.9, eps=F["fin_eps"] + 0.02)
        hi = fin2d(P, G, split, sum(pf_env(P, G, "edge", eir="hot", alpha=0.3).values()) * 1.1, eps=F["fin_eps"] - 0.03)
        cases[mode] = {"power": pw, "flux": pw / A, "cases": r, "band": [lo["base"][0], hi["base"][0]]}
    # orbit transient, lumped: mid-morning orbit, design flux in sunlight
    Cth = F["fin_mm"][0] * F["fin_mm"][1] * F["fin_mm"][2] / 1e9 * F["fin_rho"] * F["fin_cp"] + F["extra_heat_capacity_j_k"]
    T_orb = period_s(F["altitude_km"])
    ecl = eclipse_fraction(22.0, F["altitude_km"]) * T_orb
    view, eps = pf_view(P, G), F["fin_eps"]
    trans = {}
    for label, warm in (("Keep-warm in shadow", F["keepwarm_w"]), ("Idle in shadow", F["modes_w"]["Idle"])):
        T, rows = 300.0, []
        for k in range(int(4 * T_orb / 5)):
            t = k * 5.0
            ph = (t % T_orb)
            dark = abs(ph - T_orb / 2) < ecl / 2
            env = sum(pf_env(P, G, "edge", sunlit=not dark).values())
            pin = warm if dark else F["modes_w"]["Design flux"]
            T += (pin + env * A - 2 * eps * view * SIG * T ** 4 * A) * 5.0 / Cth
            if k % 12 == 0 and t >= 3 * T_orb:
                rows.append([round((t - 3 * T_orb) / 60, 2), round(T - 273.15, 2)])
        trans[label] = {"rows": rows, "max": max(r[1] for r in rows), "min": min(r[1] for r in rows)}
    tilt = []
    for deg in (0, 2, 5, 10, 20):
        e = sum(pf_env(P, G, "edge", sun_tilt=deg).values())
        r = fin2d(P, G, [F["modes_w"]["Design flux"] / 2] * 2, e)
        tilt.append([deg, round(pf_env(P, G, "edge", sun_tilt=deg)["Direct Sun at grazing angle"] * A, 2), round(r["base"][0], 1)])
    return {"area": A, "two_sided": 2 * A, "view": view, "tilt": tilt, "env_edge": pf_env(P, G, "edge"), "env_face": pf_env(P, G, "face"),
            "env_edge_total": env_e, "env_face_total": env_f, "modes": cases, "transient": trans,
            "heat_capacity": Cth, "eclipse_min": ecl / 60}


def pf_structure(P, mass_fin_kg):
    """Hand estimates only. A finite-element model and a vibration test replace them."""
    F = P["pf"]
    w, L, t = (v / 1e3 for v in F["fin_mm"])
    E = 69e9
    D = E * t ** 3 / 12                       # bending stiffness per metre width
    m_area = mass_fin_kg / (w * L)
    span = L / 2                              # hinge line, mid-span ties, end ties
    f_stowed = (math.pi / 2) * math.sqrt(D / (m_area * span ** 4))
    f_deployed = (3.516 / (2 * math.pi)) * math.sqrt(D / (m_area * L ** 4))   # cantilever from the hinge
    asd, Qf = 0.16, 10.0                      # GEVS qualification plateau g2/Hz, amplification
    grms = math.sqrt(math.pi / 2 * f_stowed * Qf * asd)
    load = 3 * grms * 9.81 * mass_fin_kg
    per_point = load / 6                      # two hinges and four tie points
    bolt_allow = 0.6 * 450e6 * 5.03e-6        # M3 A2-70 in shear
    return {"f_stowed_hz": f_stowed, "f_deployed_hz": f_deployed, "grms": grms, "load_n": load,
            "per_point_n": per_point, "m3_allow_n": bolt_allow, "margin": bolt_allow / (per_point * 1.25 * 1.4) - 1}


def link_budget(freq_mhz, tx_w, tx_gain, rx_gain, t_sys, rate_bps, range_km, losses=3.0, need=6.5):
    fspl = 32.45 + 20 * math.log10(freq_mhz) + 20 * math.log10(range_km)
    eirp = 10 * math.log10(tx_w) + tx_gain - 1.0
    cn0 = eirp - fspl - losses + rx_gain - 10 * math.log10(t_sys) + 228.6
    ebn0 = cn0 - 10 * math.log10(rate_bps)
    return {"fspl": fspl, "eirp": eirp, "cn0": cn0, "ebn0": ebn0, "margin": ebn0 - need}


def pf_links(P):
    alt = P["pf"]["altitude_km"]
    el = math.radians(10)
    rng = math.sqrt((RE + alt) ** 2 - (RE * math.cos(el)) ** 2) - RE * math.sin(el)
    dish = 10 * math.log10(0.55 * (math.pi * 3.7 / (299.792 / 2245)) ** 2)
    return {"range_km": rng,
            "S-band downlink, 2 Mbps": link_budget(2245, 2.0, 6.0, dish, 150, 2e6, rng),
            "UHF downlink, 9.6 kbps": link_budget(401, 1.0, 0.0, 14.0, 600, 9600, rng, need=12.0),
            "UHF uplink, 9.6 kbps": link_budget(401, 25.0, 14.0, 0.0, 800, 9600, rng, need=12.0)}


def pf_decay(P, mass_kg):
    F = P["pf"]
    areas = {"Flying normally": 0.30, "Wings and fin broadside to the airflow": 0.55, "Tumbling, nothing deployed": 0.12}
    rows = []
    for alt in (500, 525, 550, 600):
        for att, a in areas.items():
            cdam = F["drag_cd"] * a / mass_kg
            rows.append([alt, att, [round(decay_years(alt, cdam, f), 1) for f in (0.3, 1.0, 3.0)]])
    return {"rows": rows, "areas": areas}
