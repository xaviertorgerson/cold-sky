/* Cold Sky model, JavaScript copy. Mirrors sim/model.py; tools/crosscheck.mjs compares the two. */
(function (root) {
  "use strict";
  var SIG = 5.670374e-8, S0 = 1361, RE = 6371;

  function earthView(alt, tilt) {
    var H = (RE + alt) / RE, lam = tilt * Math.PI / 180, phi = Math.asin(1 / H);
    if (lam <= Math.PI / 2 - phi) return Math.cos(lam) / (H * H);
    if (lam >= Math.PI / 2 + phi) return 0;
    var x = Math.sqrt(H * H - 1), y = Math.abs(Math.cos(lam)) > 1e-12 ? -x / Math.tan(lam) : 0;
    y = Math.max(-1, Math.min(1, y));
    var s = Math.sqrt(1 - y * y);
    return (Math.cos(lam) * Math.acos(y) - x * Math.sin(lam) * s) / (Math.PI * H * H) + Math.atan(Math.sin(lam) * s / x) / Math.PI;
  }

  /* Panel area that cools a coolant stream from th to tc (deg C) while rejecting Q watts. */
  function areaNeeded(Q, eps, env, o) {
    o = o || {};
    var fin = o.fin == null ? 0.92 : o.fin, view = o.view == null ? 0.95 : o.view, faces = o.faces == null ? 2 : o.faces,
      tc = o.tc == null ? 45 : o.tc, th = o.th == null ? 60 : o.th, drop = o.drop == null ? 4 : o.drop, n = 400, sum = 0;
    for (var k = 0; k < n; k++) {
      var T = tc + (k + 0.5) * (th - tc) / n + 273.15 - drop, q = faces * eps * fin * view * SIG * Math.pow(T, 4) - env;
      if (q <= 0) return Infinity;
      sum += 1 / q;
    }
    return Q / n * sum;
  }
  function capacity(A, eps, env, o) { return A / areaNeeded(1, eps, env, o); }

  /* Heat absorbed by the reference radiator, W per m2 of panel, term by term. */
  function refEnv(R, alt, bmin, alpha, eps, eir, albedo, F, A) {
    var Fn = F == null ? earthView(alt, 0) : F, inc = R.albedo * S0 * Fn * Math.cos(bmin * Math.PI / 180);
    var edge = 2 * (A / 2 / R.radiator_width_m) * R.edge_thickness_m;
    return {
      "Earth infrared": eps * Fn * eir,
      "Sunlight reflected by Earth": alpha * inc * (albedo === "peak" ? 1 : 1 / Math.PI),
      "Direct Sun, pointing error": alpha * S0 * Math.sin(R.pointing_deg * Math.PI / 180),
      "Scatter off the solar array": alpha * R.array_reflect * S0 * R.array_scatter_view,
      "Sunward edges": alpha * S0 * edge / A,
      "Width of the Sun's disc": 2 * alpha * S0 * 2 * (0.266 * Math.PI / 180) / (3 * Math.PI),
      "Moon, stars, deep space": 0.01
    };
  }
  function sum(o) { var t = 0; for (var k in o) t += o[k]; return t; }

  /* One satellite against the ground, everything except chips. */
  function econ(E, R, o) {
    var G = o.offrack / E.facility_life_years + E.ground_running_per_kw_yr, kw = R.compute_kw;
    var pen = E.idle_penalty * E.rack_price_usd, ground = G * o.life * kw;
    var hw = o.build * o.noncomp, launch = o.launch * o.mass;
    return { G: G, ground: ground, hw: hw, launch: launch, idle: pen, orbit: hw + launch + pen,
             breakeven: (ground - pen - hw) / o.mass };
  }

  function interpLog(knots, year) {
    if (year <= knots[0][0]) return knots[0][1];
    for (var i = 0; i < knots.length - 1; i++) {
      var a = knots[i], b = knots[i + 1];
      if (year <= b[0]) { var f = (year - a[0]) / (b[0] - a[0]); return Math.exp(Math.log(a[1]) + f * (Math.log(b[1]) - Math.log(a[1]))); }
    }
    return knots[knots.length - 1][1];
  }
  /* Non-chip cost per kW of compute per year: [orbit, ground]. sel = {launch, build, mass, ground} scenario names. */
  function forwardCost(P, year, sel, life) {
    var F = P.forward, E = P.econ, R = P.ref, kw = R.compute_kw;
    life = life || R.life_years;
    var M = interpLog(F.kg_per_kw[sel.mass], year) * kw, b = interpLog(F.build_per_kg[sel.build], year), L = interpLog(F.launch_per_kg[sel.launch], year);
    var orbit = (b * F.noncompute_fraction * M + L * M + E.idle_penalty * E.rack_price_usd) / (kw * life);
    var g = interpLog(F.ground_off_rack[sel.ground], year) / E.facility_life_years + E.ground_running_per_kw_yr;
    return [orbit, g];
  }

  /* Heat absorbed by the pathfinder fin, W per m2 of panel (both faces). */
  function pfEnv(F, G, o) {
    o = o || {};
    var Fn = earthView(F.altitude_km, 0), Fe = earthView(F.altitude_km, 90), Fearth = o.attitude === "face" ? Fn : 2 * Fe;
    var eps = o.eps == null ? F.fin_eps : o.eps, alpha = o.alpha == null ? F.fin_alpha : o.alpha, beta = o.beta == null ? 22 : o.beta;
    var t = { "Earth infrared": eps * Fearth * F.earth_ir[o.eir || "mean"] };
    if (o.sunlit !== false) {
      t["Sunlight reflected by Earth"] = alpha * F.albedo * S0 * Fearth * Math.cos(beta * Math.PI / 180) / Math.PI;
      t["Warm back of the solar wings"] = eps * F.wing_back_eps * SIG * Math.pow(F.wing_temp_c + 273.15, 4) * G.F_in_wing;
      t["Direct Sun at grazing angle"] = alpha * S0 * Math.sin((o.tilt || 0) * Math.PI / 180);
    }
    t["Bus face behind the fin"] = eps * F.closeout_eps * SIG * Math.pow(293, 4) * G.F_in_closeout;
    return t;
  }
  function pfView(F, G) { return 1 - (G.F_in_wing + F.closeout_diffuse * G.F_in_closeout) / 2; }

  /* Steady temperature field of the fin plate. powers = [W, W]; env in W/m2. Returns deg C. */
  function fin2d(F, G, powers, env, o) {
    o = o || {};
    var w = F.fin_mm[0] / 1e3, L = F.fin_mm[1] / 1e3, t = F.fin_mm[2] / 1e3, nx = 21, nz = 44, dx = w / nx, dz = L / nz;
    var kt = (o.k == null ? F.fin_k : o.k) * t, eps = o.eps == null ? F.fin_eps : o.eps, rad = 2 * eps * pfView(F, G) * SIG;
    var cx = kt / (dx * dx), cz = kt / (dz * dz), N = nx * nz, q = new Float64Array(N), masks = [], i, j, m;
    var mx = F.module_mm[0] / 1e3, mz = F.module_mm[1] / 1e3;
    for (m = 0; m < 2; m++) {
      var cells = [];
      for (i = 0; i < nx; i++) for (j = 0; j < nz; j++)
        if (Math.abs((i + 0.5) * dx - w / 2) <= mx / 2 && Math.abs((j + 0.5) * dz - F.module_centres_z_mm[m] / 1e3) <= mz / 2) cells.push(i * nz + j);
      masks.push(cells);
      for (i = 0; i < cells.length; i++) q[cells[i]] += powers[m] / (cells.length * dx * dz);
    }
    var T = o.start && o.start.length === N ? Float64Array.from(o.start) : new Float64Array(N).fill(300), om = 1.9, it, change;
    for (it = 0; it < 6000; it++) {
      change = 0;
      for (i = 0; i < nx; i++) for (j = 0; j < nz; j++) {
        var c = i * nz + j, Tc = T[c], a = T[i > 0 ? c - nz : c], b = T[i < nx - 1 ? c + nz : c], d = T[j > 0 ? c - 1 : c], e = T[j < nz - 1 ? c + 1 : c];
        var T3 = Tc * Tc * Tc, Tn = (cx * (a + b) + cz * (d + e) + q[c] + env + 3 * rad * T3 * Tc) / (2 * cx + 2 * cz + 4 * rad * T3);
        Tn = Tc + om * (Tn - Tc);
        if (Math.abs(Tn - Tc) > change) change = Math.abs(Tn - Tc);
        T[c] = Tn;
      }
      if (change < 2e-6) break;
    }
    var out = { nx: nx, nz: nz, K: T, base: [], radiated: 0, min: 1e9, max: -1e9, mean: 0, sweeps: it };
    for (i = 0; i < N; i++) { out.radiated += rad * Math.pow(T[i], 4) * dx * dz; out.mean += T[i] / N; if (T[i] < out.min) out.min = T[i]; if (T[i] > out.max) out.max = T[i]; }
    for (m = 0; m < 2; m++) { var s = 0; for (i = 0; i < masks[m].length; i++) s += T[masks[m][i]]; out.base.push(s / masks[m].length - 273.15); }
    out.mean -= 273.15; out.min -= 273.15; out.max -= 273.15;
    var hot = powers[0] >= powers[1] ? 0 : 1;
    out.ttp = out.base[hot] + F.interface_k_per_w * Math.max(powers[0], powers[1]);
    out.eta = out.radiated / (rad * Math.pow(out.base[hot] + 273.15, 4) * w * L);
    return out;
  }

  root.CSM = { SIG: SIG, S0: S0, earthView: earthView, areaNeeded: areaNeeded, capacity: capacity, refEnv: refEnv, sum: sum,
              econ: econ, interpLog: interpLog, forwardCost: forwardCost, pfEnv: pfEnv, pfView: pfView, fin2d: fin2d };
})(typeof module !== "undefined" && module.exports ? module.exports : this);
