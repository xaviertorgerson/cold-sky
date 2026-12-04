/* Page logic: hash routes, contents menu and the interactive figures. */
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("data").textContent), m = D.m, P = m.params, R = P.ref, E = P.econ, PF = P.pf, C = window.Charts, CSM = window.CSM;
  var $ = function (q, el) { return (el || document).querySelector(q); };
  var $$ = function (q, el) { return Array.prototype.slice.call((el || document).querySelectorAll(q)); };
  var S1 = "var(--s1)", S2 = "var(--s2)", S3 = "var(--s3)", N1 = "var(--n1)", N2 = "var(--n2)", fmt = C.fmt, h = C.h, W = {};
  var money = function (v) { return Math.abs(v) >= 1e6 ? "$" + fmt(v / 1e6, 2) + "M" : "$" + fmt(v); };

  /* ---------- controls */
  function range(host, label, min, max, step, value, show, on) {
    var wrap = h("label", "ctl", host), top = h("span", "ctl-l", wrap, label + " "), out = h("output", "", top), inp = h("input", "", wrap);
    inp.type = "range"; inp.min = min; inp.max = max; inp.step = step; inp.value = value;
    function upd() { out.textContent = show(+inp.value); }
    inp.addEventListener("input", function () { upd(); on(+inp.value); });
    upd();
    return { set: function (v) { inp.value = v; upd(); } };
  }
  function choice(host, label, options, value, on) {
    var g = h("div", "ctl", host), btns = [];
    g.setAttribute("role", "group"); g.setAttribute("aria-label", label);
    h("span", "ctl-l", g, label);
    var row = h("div", "seg", g);
    function mark(v) { btns.forEach(function (b, i) { b.setAttribute("aria-pressed", options[i][0] === v ? "true" : "false"); }); }
    options.forEach(function (o) { var b = h("button", "", row, o[1]); b.type = "button"; b.addEventListener("click", function () { mark(o[0]); on(o[0]); }); btns.push(b); });
    mark(value);
    return { set: mark };
  }
  function select(host, label, options, value, on) {
    var wrap = h("label", "ctl", host);
    h("span", "ctl-l", wrap, label);
    var sel = h("select", "", wrap);
    options.forEach(function (o) { var x = h("option", "", sel, o); x.value = o; });
    sel.value = value;
    sel.addEventListener("change", function () { on(sel.value); });
    return sel;
  }
  function tiles(host, items) {
    host.textContent = "";
    items.forEach(function (it) { var t = h("div", "tile", host); h("span", "", t, it[0]); h("b", "", t, it[1]); if (it[2]) h("small", "", t, it[2]); });
  }
  function parts(fig) { return { ctl: $(".ctls", fig), out: $(".out", fig), chart: $(".chart", fig) }; }
  var hotEnv = CSM.sum(CSM.refEnv(R, R.altitude_km, m.ref.orbit.beta_min, R.alpha_aged, R.eps_aged, R.earth_ir_hot, "avg", null, m.ref.radiator.area));

  /* ---------- home: the satellite to scale, seen from the Sun and from the side */
  W.hero = function (fig) {
    var svg = $("svg", fig), el = parts(fig), st = { tc: R.coolant_in_c }, al = m.ref.array.wing_len, ah = m.ref.array.height, wd = R.radiator_width_m, s = C.s, cx = 66;
    function label(x, y, t, anchor) { s("text", { x: x, y: y, "class": "hl", "text-anchor": anchor || "start" }, svg, t); }
    function draw() {
      var A = CSM.areaNeeded(m.ref.Q_kw * 1e3, R.eps_aged, hotEnv, { tc: st.tc, th: st.tc + 15 }) / (1 - R.pipes_lost) * (1 + R.margin);
      A = Math.ceil(A / 10 - 1e-9) * 10;
      var L = A / 2 / wd, top = -1.5 - L, i;
      svg.textContent = "";
      [-1, 1].forEach(function (k) {
        var x0 = k > 0 ? 3 : -3 - al, y0 = k > 0 ? 1.5 : top;
        /* left view: along the Sun's rays */
        s("rect", { x: x0, y: -ah / 2, width: al, height: ah, fill: S2 }, svg);
        for (i = 1; i < 13; i++) s("rect", { x: x0 + i * al / 13 - 0.07, y: -ah / 2, width: 0.14, height: ah, fill: "var(--paper)" }, svg);
        s("rect", { x: k > 0 ? 1.5 : -3, y: -0.2, width: 1.5, height: 0.4, fill: "var(--mute)" }, svg);
        s("rect", { x: -0.2, y: y0, width: 0.4, height: L, fill: S1 }, svg);
        /* right view: a quarter turn round. The Sun is to the left, the radiator's face is toward the reader */
        s("rect", { x: cx - 1, y: y0, width: wd, height: L, fill: S1 }, svg);
        for (i = 1; i < 5; i++) s("rect", { x: cx - 1, y: y0 + i * L / 5 - 0.07, width: wd, height: 0.14, fill: "var(--paper)" }, svg);
      });
      s("rect", { x: -1.5, y: -1.5, width: 3, height: 3, fill: "var(--ink)" }, svg);
      s("rect", { x: cx - 1.5, y: -1.5, width: 3, height: 3, fill: "var(--ink)" }, svg);
      s("rect", { x: cx - 1.9, y: -ah / 2, width: 0.4, height: ah, fill: S2 }, svg);
      [-0.62, -0.3, 0.3, 0.62].forEach(function (f) {            /* sunlight, parallel to the radiator's faces */
        var y = f * (1.5 + L);
        s("rect", { x: cx - 13, y: y - 0.12, width: 9.2, height: 0.24, fill: "var(--mute)" }, svg);
        s("path", { d: "M" + (cx - 2.6) + "," + y + "l-1.8,-0.9v1.8z", fill: "var(--mute)" }, svg);
      });
      label(48.5, -ah / 2 - 1.5, "SOLAR ARRAY " + fmt(m.ref.array.area) + " m²", "end");
      label(1.6, top + 3, "RADIATOR, COLD SKY");
      label(cx + 2, top - 1.5, fmt(L, 1) + " × " + fmt(wd) + " m", "middle");
      label(cx - 13, -0.62 * (1.5 + L) - 1.6, "SUN");
      label(0, 46.5, "SEEN FROM THE SUN", "middle");
      label(84, 46.5, "FROM THE SIDE", "end");
      s("rect", { x: -48.5, y: 40.4, width: 20, height: 0.35, fill: "var(--ink)" }, svg);
      label(-48.5, 39.2, "20 m");
      el.out.textContent = "Left, the view along the Sun's rays. The radiator's faces lie parallel to the rays, so the Sun sees only a 25 mm edge. Right, the same satellite a quarter turn round. Each radiator wing is "
        + fmt(L, 1) + " × " + fmt(wd) + " m. Together they make " + fmt(A) + " m², " + fmt(100 * A / m.ref.array.area) + "% of the array's area, for " + fmt(R.compute_kw) + " kW of chips.";
    }
    range(el.ctl, "Coolant into the chips", 30, 85, 1, st.tc, function (v) { return v + " °C"; }, function (v) { st.tc = v; draw(); });
    draw();
  };

  /* ---------- physics: radiator calculator */
  W.radiator = function (fig) {
    var el = parts(fig), st = { q: 200, tc: 45, earth: "face", coat: "aged" };
    function draw() {
      var aged = st.coat === "aged", eps = aged ? R.eps_aged : R.eps_new, alpha = aged ? R.alpha_aged : R.alpha_new;
      var F = st.earth === "face" ? null : st.earth === "edge" ? 2 * m.ref.orbit.F_edge : 0;
      var env = CSM.sum(CSM.refEnv(R, R.altitude_km, m.ref.orbit.beta_min, alpha, eps, R.earth_ir_hot, "avg", F, 330));
      var A = CSM.areaNeeded(st.q * 1e3, eps, env, { tc: st.tc, th: st.tc + 15 }), flux = st.q * 1e3 / A;
      tiles(el.out, [["Radiator area", isFinite(A) ? fmt(A) + " m²" : "No size works", isFinite(A) ? "two wings of " + fmt(A / 12, 1) + " × 6 m" : "the surroundings are warmer than the radiator"],
        ["Heat rejected per m² of panel", isFinite(A) ? fmt(flux) + " W" : "0 W", "absorbing " + fmt(env) + " W per m² from its surroundings"]]);
      C.bars(el.chart, { unit: "W per m²", head: "Radiator", rows: [
        { label: "Your settings", value: isFinite(A) ? flux : 0 },
        { label: "CS-200 at year 7, worst case", value: m.ref.radiator.flux_design, color: N1 },
        { label: "CS-200 when new", value: m.ref.radiator.flux_new, color: N1 },
        { label: "SpaceX AI1, as published", value: 175e3 / 160, color: N1 },
        { label: "International Space Station", value: 70e3 / 422, color: N1 }] });
    }
    range(el.ctl, "Heat to reject", 20, 1000, 10, st.q, function (v) { return fmt(v) + " kW"; }, function (v) { st.q = v; draw(); });
    range(el.ctl, "Coolant into the chips", 0, 90, 1, st.tc, function (v) { return v + " °C"; }, function (v) { st.tc = v; draw(); });
    choice(el.ctl, "Earth", [["face", "One face toward Earth"], ["edge", "Edge-on to Earth"], ["none", "No Earth"]], st.earth, function (v) { st.earth = v; draw(); });
    choice(el.ctl, "Coating", [["aged", "Year 7"], ["new", "New"]], st.coat, function (v) { st.coat = v; draw(); });
    draw();
  };

  /* ---------- thermal */
  W.gains = function (fig) {
    var el = parts(fig), g = m.ref.radiator.gains;
    function draw(k) {
      C.bars(el.chart, { table: false, digits: 1, unit: "kW", rows: g.map(function (r) { return { label: r[0], value: Math.max(r[k], 0.02), text: r[k] < 0.05 ? "under 0.01 kW" : null }; }) });
    }
    choice(el.ctl, "Coating", [[2, "Year 7"], [1, "New"]], 2, draw);
    draw(2);
  };
  W.bridge = function (fig) { C.waterfall(parts(fig).chart, { unit: "m²", steps: m.ref.radiator.bridge }); };
  W.montecarlo = function (fig) {
    var mc = m.ref.montecarlo;
    C.columns(parts(fig).chart, { bins: mc.hist, width: mc.hist[1][0] - mc.hist[0][0], unit: "kW", xlabel: "Heat the radiator can reject at year 7, kW",
      ref: { x: m.ref.Q_kw, label: fmt(m.ref.Q_kw) + " kW load" }, legend: [["Holds full power", S1], ["Needs throttle", S2]] });
  };
  W.transient = function (fig) {
    var tr = m.ref.transient, a = tr["Margin intact"].rows, b = tr["All margin used"].rows, t0 = a[0][0], T = m.ref.orbit.period_min, ec = m.ref.orbit.eclipse_max_min;
    C.lines(parts(fig).chart, { x: a.map(function (r) { return r[0] - t0; }), unit: "°C", digits: 1, ymin: 15, ymax: 50, xlabel: "Minutes around one orbit, starting on the sunlit side", xname: "Minute",
      series: [{ name: "Margin intact", color: S1, values: a.map(function (r) { return r[1]; }) }, { name: "All margin used", color: S2, values: b.map(function (r) { return r[1]; }) }],
      bands: [{ x0: T / 2 - ec / 2, x1: T / 2 + ec / 2, label: "shadow" }], refs: [{ y: R.coolant_in_c, label: "45 °C limit" }], label: "Coolant temperature through the worst orbit. Arrow keys read values." });
  };
  W.powerlife = function (fig) {
    var rows = m.ref.power_life.rows;
    C.lines(parts(fig).chart, { x: rows.map(function (r) { return r[0]; }), unit: "kW", digits: 0, ymin: 185, ymax: 262, xlabel: "Years in orbit", xname: "Year", xfmt: function (v) { return fmt(v, v % 1 ? 1 : 0); },
      series: [{ name: "Array output", color: S2, values: rows.map(function (r) { return r[1]; }) }], refs: [{ y: m.ref.Q_kw, label: fmt(m.ref.Q_kw) + " kW load" }], tableRows: 8 });
  };

  /* ---------- design */
  W.mass = function (fig) {
    var order = ["Computer", "Solar array", "Radiator", "Bus and everything else", "Margin"], b = m.ref.builds;
    C.stack(parts(fig).chart, { table: false, fmt: function (v) { return fmt(v) + " kg"; }, parts: [[order[0], S3], [order[1], S2], [order[2], S1], [order[3], N1], [order[4], N2]],
      rows: Object.keys(b).map(function (k) { return { label: k, values: order.map(function (o) { return b[k][o]; }), note: fmt(b[k].total / 1e3, 1) + " t" }; }) });
  };

  /* ---------- economics */
  W.breakeven = function (fig) {
    var el = parts(fig), names = Object.keys(m.ref.builds), st = { launch: 750, build: 1000, life: 7, mass: "Design", offrack: E.ground_off_rack_per_kw }, ctl = {};
    function draw() {
      var b = m.ref.builds[st.mass], e = CSM.econ(E, R, { offrack: st.offrack, life: st.life, build: st.build, launch: st.launch, mass: b.total, noncomp: b.noncompute });
      var ratio = e.orbit / e.ground;
      tiles(el.out, [["Orbit against ground", ratio <= 1 ? fmt(100 * (1 - ratio)) + "% cheaper" : fmt(ratio, 1) + " times the cost", money(e.orbit) + " against " + money(e.ground) + " per satellite"],
        ["Launch price that breaks even", e.breakeven > 0 ? "$" + fmt(e.breakeven) + " per kg" : "None", e.breakeven > 0 ? "$" + fmt(e.breakeven * 1e5 / 1e6) + " to $" + fmt(e.breakeven * 1.5e5 / 1e6) + " million per Starship flight" : "the satellite alone costs more than the ground bill"]]);
      C.stack(el.chart, { head: "Bill", fmt: money, parts: [["Satellite without computer", S1], ["Launch", S2], ["Chips idle in shadow", N1], ["Building, power and cooling", N2]],
        rows: [{ label: "Orbit, " + st.life + " years", values: [e.hw, e.launch, e.idle, 0] }, { label: "Ground, " + st.life + " years", values: [0, 0, 0, e.ground] }] });
    }
    var presets = h("div", "ctl", el.ctl); h("span", "ctl-l", presets, "Start from"); var row = h("div", "seg", presets);
    [["Today", 750, 1000], ["Break-even", Math.round(m.econ.launch_breakeven), E.build_target_per_kg], ["Launch at $100 per kg", 100, E.build_target_per_kg]].forEach(function (p) {
      var bt = h("button", "", row, p[0]); bt.type = "button";
      bt.addEventListener("click", function () { st.launch = p[1]; st.build = p[2]; ctl.launch.set(p[1]); ctl.build.set(p[2]); draw(); });
    });
    ctl.launch = range(el.ctl, "Launch price", 50, 1500, 5, st.launch, function (v) { return "$" + fmt(v) + " per kg"; }, function (v) { st.launch = v; draw(); });
    ctl.build = range(el.ctl, "Building the satellite, without computer", 100, 1500, 10, st.build, function (v) { return "$" + fmt(v) + " per kg"; }, function (v) { st.build = v; draw(); });
    range(el.ctl, "Satellite life", 3, 12, 1, st.life, function (v) { return v + " years"; }, function (v) { st.life = v; draw(); });
    range(el.ctl, "Ground build cost outside the racks", 10000, 35000, 500, st.offrack, function (v) { return "$" + fmt(v) + " per kW"; }, function (v) { st.offrack = v; draw(); });
    choice(el.ctl, "Satellite mass", names.map(function (n) { return [n, n + ", " + fmt(m.ref.builds[n].total / 1e3, 1) + " t"]; }), st.mass, function (v) { st.mass = v; draw(); });
    draw();
  };
  W.fleet = function (fig) {
    var el = parts(fig), st = { v: "Design", gw: 1, launch: 750, build: 1000, life: 7, rate: 52 }, ctl = {};
    function draw() {
      var b = m.ref.builds[st.v], n = Math.ceil(st.gw * 1e6 / R.compute_kw);
      var e = CSM.econ(E, R, { offrack: E.ground_off_rack_per_kw, life: st.life, build: st.build, launch: st.launch, mass: b.total, noncomp: b.noncompute });
      var ship = Math.floor(E.starship_payload_t[0] * 1e3 / b.total), flights = Math.ceil(n / ship), chips = n * E.rack_price_usd;
      var orbit = n * e.orbit + chips, ground = n * e.ground + chips, bn = function (v) { return "$" + fmt(v / 1e9, 1) + "B"; };
      tiles(el.out, [["Satellites", fmt(n), fmt(n * b.total / 1e3) + " t to orbit"],
        ["Starship flights", fmt(flights), fmt(flights / st.rate, 1) + " years at " + st.rate + " a year"],
        ["Orbit against ground", orbit <= ground ? fmt(100 * (1 - orbit / ground)) + "% cheaper" : fmt(orbit / ground, 2) + " times the cost", bn(orbit) + " against " + bn(ground) + ", chips included"]]);
      C.stack(el.chart, { head: "Bill", fmt: bn, parts: [["Chips", S3], ["Satellites without computers", S1], ["Launch", S2], ["Chips idle in shadow", N1], ["Building, power and cooling", N2]],
        rows: [{ label: "Orbit, " + st.life + " years", values: [chips, n * e.hw, n * e.launch, n * e.idle, 0] }, { label: "Ground, " + st.life + " years", values: [chips, 0, 0, 0, n * e.ground] }] });
    }
    choice(el.ctl, "Variant", [["Design", "Conservative, 45 °C"], ["Hot-chip", "Hot-chip, " + R.hot.coolant_in_c + " °C"]], st.v, function (v) { st.v = v; draw(); });
    var presets = h("div", "ctl", el.ctl); h("span", "ctl-l", presets, "Prices"); var row = h("div", "seg", presets);
    [["Today", 750, 1000], ["Break-even", Math.round(m.econ.launch_breakeven), E.build_target_per_kg], ["Launch at $100 per kg", 100, E.build_target_per_kg]].forEach(function (p) {
      var bt = h("button", "", row, p[0]); bt.type = "button";
      bt.addEventListener("click", function () { st.launch = p[1]; st.build = p[2]; ctl.launch.set(p[1]); ctl.build.set(p[2]); draw(); });
    });
    range(el.ctl, "Compute", 0.5, 10, 0.5, st.gw, function (v) { return fmt(v, 1) + " GW"; }, function (v) { st.gw = v; draw(); });
    ctl.launch = range(el.ctl, "Launch price", 50, 1500, 5, st.launch, function (v) { return "$" + fmt(v) + " per kg"; }, function (v) { st.launch = v; draw(); });
    ctl.build = range(el.ctl, "Building the satellites, without computers", 100, 1500, 10, st.build, function (v) { return "$" + fmt(v) + " per kg"; }, function (v) { st.build = v; draw(); });
    range(el.ctl, "Satellite life", 3, 12, 1, st.life, function (v) { return v + " years"; }, function (v) { st.life = v; draw(); });
    range(el.ctl, "Starship flights a year for this fleet", 12, 400, 4, st.rate, function (v) { return fmt(v); }, function (v) { st.rate = v; draw(); });
    draw();
  };
  W.forward = function (fig) {
    var el = parts(fig), F = P.forward, sel = { launch: "Learning curve", build: "Starlink-like", mass: "Design mass", ground: "Flat" }, years = m.forward.years;
    function draw() {
      var o = [], g = [], cross = null;
      years.forEach(function (y) { var c = CSM.forwardCost(P, y, sel); o.push(c[0]); g.push(c[1]); if (cross === null && c[0] <= c[1]) cross = y; });
      tiles(el.out, [["Orbit beats the ground from", cross === null ? "Not by 2040" : String(cross), cross === null ? "under these four scenarios" : "for a satellite ordered that year"]]);
      C.lines(el.chart, { x: years, unit: "$ per kW-year", digits: 0, ymin: 0, xlabel: "Year the satellite or data center is ordered", xname: "Year", xfmt: String, tickDigits: 0,
        series: [{ name: "Orbit", color: S1, values: o }, { name: "Ground", color: N1, values: g }],
        marks: cross === null ? [] : [{ x: cross, y: o[years.indexOf(cross)], label: "crosses in " + cross }], label: "Cost per kW-year, orbit and ground, by year. Arrow keys read values." });
    }
    [["launch", "Launch price", "launch_per_kg"], ["build", "Satellite build cost", "build_per_kg"], ["mass", "Satellite mass", "kg_per_kw"], ["ground", "Ground build cost", "ground_off_rack"]].forEach(function (d) {
      select(el.ctl, d[1], Object.keys(F[d[2]]), sel[d[0]], function (v) { sel[d[0]] = v; draw(); });
    });
    draw();
  };

  /* ---------- pathfinder: live temperature map of the fin */
  var RAMP = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
    .map(function (x) { return [parseInt(x.slice(1, 3), 16), parseInt(x.slice(3, 5), 16), parseInt(x.slice(5, 7), 16)]; });
  function isDark() { var t = document.documentElement.getAttribute("data-theme"); return t ? t === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches; }
  function ramp(f, dark) {
    f = Math.max(0, Math.min(1, dark ? 1 - f : f)) * (RAMP.length - 1);
    var i = Math.min(RAMP.length - 2, Math.floor(f)), a = RAMP[i], b = RAMP[i + 1], t = f - i;
    return "rgb(" + Math.round(a[0] + (b[0] - a[0]) * t) + "," + Math.round(a[1] + (b[1] - a[1]) * t) + "," + Math.round(a[2] + (b[2] - a[2]) * t) + ")";
  }
  W.fin = function (fig) {
    var el = parts(fig), G = m.pf.geometry, st = { a: 35, b: 35, att: "edge", coat: "new", tilt: 0 }, ctl = {}, last = null, res = null, LO = 0, HI = 100;
    function span() { LO = 5 * Math.floor(res.min / 5); HI = Math.max(LO + 15, 5 * Math.ceil(res.max / 5)); }
    var cv = h("canvas", "", el.chart), scale = h("div", "scale", el.chart), note = h("p", "note", el.chart);
    cv.setAttribute("role", "img");
    function paint() {
      if (!res) return;
      var dark = isDark(), W = el.chart.clientWidth, H = Math.round(W * PF.fin_mm[0] / PF.fin_mm[1]), dpr = Math.min(2, window.devicePixelRatio || 1), ctx = cv.getContext("2d");
      cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + "px"; cv.style.height = H + "px"; ctx.scale(dpr, dpr);
      var cw = W / res.nz, ch = H / res.nx, i, j;
      for (i = 0; i < res.nx; i++) for (j = 0; j < res.nz; j++) { ctx.fillStyle = ramp((res.K[i * res.nz + j] - 273.15 - LO) / (HI - LO), dark); ctx.fillRect(j * cw, i * ch, cw + 0.6, ch + 0.6); }
      var ink = getComputedStyle(document.documentElement).getPropertyValue("--ink").trim(), card = getComputedStyle(document.documentElement).getPropertyValue("--card").trim();
      ctx.font = "600 13px " + getComputedStyle(document.body).fontFamily; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      PF.module_centres_z_mm.forEach(function (z, k) {
        var x = z / PF.fin_mm[1] * W, y = H / 2, mw = PF.module_mm[1] / PF.fin_mm[1] * W, mh = PF.module_mm[0] / PF.fin_mm[0] * H, txt = fmt(res.base[k]) + " °C";
        ctx.strokeStyle = ink; ctx.lineWidth = 1.5; ctx.strokeRect(x - mw / 2, y - mh / 2, mw, mh);
        var tw = ctx.measureText(txt).width + 12;
        ctx.fillStyle = card; ctx.fillRect(x - tw / 2, y - 11, tw, 22); ctx.fillStyle = ink; ctx.fillText(txt, x, y + 1);
      });
      cv.setAttribute("aria-label", "Temperature map of the fin. Module seats at " + fmt(res.base[0]) + " and " + fmt(res.base[1]) + " degrees C. Coldest point " + fmt(res.min) + " degrees C.");
      scale.textContent = "";
      var bar = h("i", "", scale), stops = [];
      for (i = 0; i <= 6; i++) stops.push(ramp(i / 6, dark));
      bar.style.background = "linear-gradient(90deg," + stops.join(",") + ")";
      [0, 1, 2, 3].forEach(function (k) { h("span", "", scale, fmt(LO + (HI - LO) * k / 3) + " °C"); });
    }
    function draw() {
      var aged = st.coat === "aged", eps = aged ? 0.85 : PF.fin_eps, alpha = aged ? 0.30 : PF.fin_alpha;
      var env = CSM.sum(CSM.pfEnv(PF, G, { attitude: st.att, eps: eps, alpha: alpha, tilt: st.tilt }));
      res = CSM.fin2d(PF, G, [st.a, st.b], env, { eps: eps, start: last });
      last = res.K;
      span();
      var ok = res.ttp <= PF.ttp_limit_c, tot = st.a + st.b;
      tiles(el.out, [["Module seats", fmt(res.base[0]) + " and " + fmt(res.base[1]) + " °C", "coldest point on the fin " + fmt(res.min) + " °C"],
        ["Heat per m² of panel", fmt(tot / G.area) + " W", fmt(tot) + " W from the modules, " + fmt(env * G.area) + " W absorbed"],
        ["Module limit of " + PF.ttp_limit_c + " °C", (ok ? "✓ Within limit" : "✕ Over the limit"), "hottest module plate at " + fmt(res.ttp) + " °C"]]);
      paint();
      note.textContent = "The plate works at " + fmt(100 * res.eta) + "% of an ideal fin held at the hotter seat's temperature. Outlined boxes are the two module seats. The hinge is on the left.";
    }
    var presets = h("div", "ctl", el.ctl); h("span", "ctl-l", presets, "Experiment"); var row = h("div", "seg", presets);
    [["E1 Design flux", 27.5, 27.5], ["E2 Full power", 35, 35], ["E3 Stress", 50, 50], ["E6 One module", 70, 0]].forEach(function (p) {
      var bt = h("button", "", row, p[0]); bt.type = "button";
      bt.addEventListener("click", function () { st.a = p[1]; st.b = p[2]; ctl.a.set(p[1]); ctl.b.set(p[2]); draw(); });
    });
    ctl.a = range(el.ctl, "Module nearer the hinge", 0, 75, 2.5, st.a, function (v) { return fmt(v, v % 1 ? 1 : 0) + " W"; }, function (v) { st.a = v; draw(); });
    ctl.b = range(el.ctl, "Module nearer the tip", 0, 75, 2.5, st.b, function (v) { return fmt(v, v % 1 ? 1 : 0) + " W"; }, function (v) { st.b = v; draw(); });
    range(el.ctl, "Sun off the fin plane", 0, 20, 1, 0, function (v) { return v + "°"; }, function (v) { st.tilt = v; draw(); });
    choice(el.ctl, "Fin and Earth", [["edge", "Edge-on"], ["face", "One face toward Earth"]], st.att, function (v) { st.att = v; draw(); });
    choice(el.ctl, "Coating", [["new", "New"], ["aged", "Aged"]], st.coat, function (v) { st.coat = v; draw(); });
    cv.addEventListener("pointermove", function (e) {
      var b = cv.getBoundingClientRect(), j = Math.min(res.nz - 1, Math.floor((e.clientX - b.left) / b.width * res.nz)), i = Math.min(res.nx - 1, Math.floor((e.clientY - b.top) / b.height * res.nx));
      C.showTip(e.clientX, e.clientY, fmt((j + 0.5) * PF.fin_mm[1] / res.nz) + " mm from the hinge", [[fmt(res.K[i * res.nz + j] - 273.15, 1) + " °C", "plate temperature", null]]);
    });
    cv.addEventListener("pointerleave", C.hideTip);
    if (window.ResizeObserver) new ResizeObserver(paint).observe(el.chart);
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", paint);
    new MutationObserver(paint).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    draw();
  };

  /* ---------- 3D viewers */
  function viewer(fig, name, views, label, onPick) {
    var host = $(".stage", fig), el = parts(fig), v = new window.Viewer(host, D.cad[name], { path: "meshes/" + name + ".json", view: views[0].slice(1), label: label, onPick: onPick });
    var slider = h("label", "ctl", el.ctl), top = h("span", "ctl-l", slider, "Stowed, deployed, exploded "), out = h("output", "", top, "Deployed"), inp = h("input", "", slider);
    inp.type = "range"; inp.min = 0; inp.max = 2; inp.step = 0.01; inp.value = 1;
    inp.addEventListener("input", function () { var s = +inp.value; out.textContent = s < 0.03 ? "Stowed" : s < 0.97 ? "Deploying" : s <= 1.03 ? "Deployed" : "Exploded"; v.set("s", s); });
    var g = h("div", "ctl", el.ctl); h("span", "ctl-l", g, "View"); var row = h("div", "seg", g);
    views.forEach(function (vw) { var b = h("button", "", row, vw[0]); b.type = "button"; b.addEventListener("click", function () { v.view(vw[1], vw[2]); }); });
    [["Zoom in", 1.25, "+"], ["Zoom out", 0.8, "−"]].forEach(function (z) { var b = h("button", "", row, z[2]); b.type = "button"; b.setAttribute("aria-label", z[0]); b.addEventListener("click", function () { v.zoom(z[1]); }); });
    return v;
  }
  W["viewer-reference"] = function (fig) {
    var card = $(".out", fig);
    viewer(fig, "reference", [["Three-quarter", 58, 20], ["As the Sun sees it", 90, 0], ["From the side", 0, 0]], "3D model of the CS-200 reference satellite. Drag to turn it.",
      function (it) { card.textContent = it ? it.label : "Drag to turn the model. Tap a part to name it."; });
  };
  W["viewer-pathfinder"] = function (fig) {
    var card = $(".out", fig), bom = {};
    m.pf.bom.forEach(function (b) { bom[b.id] = b; });
    viewer(fig, "pathfinder", [["Tail side", -52, 20], ["As the Sun sees it", 90, 0], ["Under the fin", -70, -32], ["Front", 122, 18]], "3D model of the CS-P16 pathfinder. Drag to turn it.",
      function (it) {
        card.textContent = "";
        if (!it) { card.textContent = "Drag to turn the model. Tap a part for its line in the parts list."; return; }
        var b = bom[it.bom];
        h("b", "", card, it.label);
        if (b) {
          h("span", "", card, b.id + " · " + (b.make_buy === "make" ? "made to drawing" : "bought") + " · " + b.qty + " off · " + fmt(b.mass_g) + " g each · $" + fmt(b.unit_usd) + " each (" + b.basis + ")");
          h("span", "", card, b.candidate + (b.process ? ". " + b.process : "") + ". " + b.notes);
        }
      });
  };

  /* ---------- build: parts list */
  W.bom = function (fig) {
    var el = parts(fig), rows = m.pf.bom, st = { group: "All groups", mb: "all" }, groups = ["All groups"].concat(Object.keys(m.pf.groups));
    function draw() {
      var list = rows.filter(function (b) { return (st.group === "All groups" || b.group === st.group) && (st.mb === "all" || b.make_buy === st.mb); });
      var mass = 0, usd = 0;
      list.forEach(function (b) { mass += b.qty * b.mass_g; usd += b.qty * b.unit_usd; });
      tiles(el.out, [["Lines shown", String(list.length), "of " + rows.length], ["Mass", fmt(mass / 1e3, 2) + " kg", "before 20% margin"], ["Cost", "$" + fmt(usd), "flight hardware"]]);
      el.chart.textContent = "";
      var t = h("table", "bom", h("div", "tw", el.chart)), tr = h("tr", "", h("thead", "", t)), tb = h("tbody", "", t);
      ["ID", "Item", "Qty", "Mass", "Cost", "Price basis"].forEach(function (c, i) { h("th", i > 1 && i < 5 ? "n" : "", tr, c); });
      list.forEach(function (b) {
        var r = h("tr", "", tb), cell, btn, more;
        h("td", "id", r, b.id);
        cell = h("td", "", r); btn = h("button", "", cell, b.item); btn.type = "button"; btn.setAttribute("aria-expanded", "false");
        h("td", "n", r, String(b.qty)); h("td", "n", r, fmt(b.qty * b.mass_g) + " g"); h("td", "n", r, "$" + fmt(b.qty * b.unit_usd)); h("td", "", r, b.basis);
        more = h("tr", "more", tb); more.hidden = true;
        var td = h("td", "", more); td.colSpan = 6;
        h("span", "", td, (b.make_buy === "make" ? "Make: " : "Buy: ") + b.candidate + "."); if (b.process) h("span", "", td, "Process: " + b.process + ".");
        h("span", "", td, b.notes + " Lead time about " + b.lead_weeks + " weeks.");
        btn.addEventListener("click", function () { more.hidden = !more.hidden; btn.setAttribute("aria-expanded", more.hidden ? "false" : "true"); });
      });
    }
    select(el.ctl, "Group", groups, st.group, function (v) { st.group = v; draw(); });
    choice(el.ctl, "Show", [["all", "Everything"], ["make", "Parts you make"], ["buy", "Parts you buy"]], st.mb, function (v) { st.mb = v; draw(); });
    draw();
  };

  /* ---------- routes and menu */
  var pages = $$("main > section.page"), menu = $(".menu"), toc = $("#toc");
  function closeMenu() { toc.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); }
  menu.addEventListener("click", function () { var open = toc.classList.toggle("open"); menu.setAttribute("aria-expanded", open ? "true" : "false"); });
  function route(first) {
    var hash = location.hash.replace("#", "") || "home", slug = hash.split("-")[0], page = document.getElementById(slug);
    if (!page || pages.indexOf(page) < 0) { slug = hash = "home"; page = document.getElementById("home"); }
    pages.forEach(function (p) { p.hidden = p !== page; });
    $$("#toc a").forEach(function (a) { if (a.getAttribute("href") === "#" + slug) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    $("#where").textContent = page.getAttribute("data-title");
    closeMenu();
    $$("[data-widget]", page).forEach(function (el) {
      if (el._on) return; el._on = true;
      try { W[el.getAttribute("data-widget")](el); } catch (err) { if (window.console) console.error(el.getAttribute("data-widget"), err); }
    });
    var target = hash !== slug ? document.getElementById(hash) : null;
    if (target) target.scrollIntoView(); else if (!first) window.scrollTo(0, 0);
  }
  window.addEventListener("hashchange", function () { route(false); });
  route(true);
})();
