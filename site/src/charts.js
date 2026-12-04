/* Small SVG chart kit. Charts are drawn at the container's real pixel width so text stays legible on phones. */
(function (root) {
  "use strict";
  var NS = "http://www.w3.org/2000/svg", C = {}, tipEl = null;

  function s(tag, attrs, parent, text) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function h(tag, cls, parent, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function fmt(v, d) { return Number(v).toLocaleString("en-US", { maximumFractionDigits: d || 0, minimumFractionDigits: d || 0 }); }
  C.s = s; C.h = h; C.fmt = fmt;

  /* One shared tooltip. rows = [[value, label, colour or null]]; title optional. */
  function showTip(x, y, title, rows) {
    if (!tipEl) tipEl = h("div", "tip", document.body);
    tipEl.textContent = "";
    if (title) h("div", "tip-t", tipEl, title);
    rows.forEach(function (r) {
      var row = h("div", "tip-r", tipEl);
      if (r[2]) h("i", "", row).style.background = r[2];
      h("b", "", row, r[0]);
      h("span", "", row, r[1]);
    });
    tipEl.hidden = false;
    var w = tipEl.offsetWidth, vw = document.documentElement.clientWidth;
    tipEl.style.left = Math.max(8, Math.min(vw - w - 8, x - w / 2)) + "px";
    tipEl.style.top = Math.max(8, y - tipEl.offsetHeight - 14) + "px";
  }
  function hideTip() { if (tipEl) tipEl.hidden = true; }
  function bindTip(node, title, rows, label) {
    node.setAttribute("tabindex", "0");
    node.setAttribute("role", "img");
    node.setAttribute("aria-label", label || (title ? title + ": " : "") + rows.map(function (r) { return r[1] + " " + r[0]; }).join(", "));
    node.addEventListener("pointermove", function (e) { showTip(e.clientX, e.clientY, title, rows); });
    node.addEventListener("pointerleave", hideTip);
    node.addEventListener("focus", function () { var b = node.getBoundingClientRect(); showTip(b.left + b.width / 2, b.top, title, rows); });
    node.addEventListener("blur", hideTip);
  }
  C.showTip = showTip; C.hideTip = hideTip;

  /* Table twin under a chart. */
  C.table = function (host, head, rows) {
    var d = h("details", "tv", host), t;
    h("summary", "", d, "Table view");
    t = h("table", "", h("div", "tw", d));
    var tr = h("tr", "", h("thead", "", t));
    head.forEach(function (c) { h("th", "", tr, c); });
    var tb = h("tbody", "", t);
    rows.forEach(function (r) { var x = h("tr", "", tb); r.forEach(function (c, i) { h("td", i ? "n" : "", x, c); }); });
  };
  C.legend = function (host, items, line) {
    var l = h("div", "legend", host);
    items.forEach(function (it) { var x = h("span", "", l); h("i", line ? "ln" : "", x).style.background = it[1]; x.appendChild(document.createTextNode(it[0])); });
  };

  /* Draw into host at its current width and redraw when the width changes. draw(svg, W) returns the height. */
  function mount(host, draw) {
    var box = h("div", "plot", host), last = 0;
    function go() {
      var W = Math.floor(box.clientWidth);
      if (!W || W === last) return;
      last = W;
      box.textContent = "";
      var svg = s("svg", { width: W, role: "group" }, box), H = draw(svg, W);
      svg.setAttribute("height", H);
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    }
    go();
    if (root.ResizeObserver) new ResizeObserver(go).observe(box);
    return go;
  }
  function ticks(lo, hi, n) {
    var span = hi - lo, step = Math.pow(10, Math.floor(Math.log10(span / n))), err = span / n / step, out = [];
    step *= err >= 7.5 ? 10 : err >= 3.5 ? 5 : err >= 1.5 ? 2 : 1;
    for (var v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toPrecision(12));
    return out;
  }
  function bar(x, y, w, t) {   /* square at the baseline, 4 px rounded at the data end */
    var r = Math.min(4, w, t / 2);
    return "M" + x + "," + y + "h" + (w - r) + "a" + r + "," + r + " 0 0 1 " + r + "," + r + "v" + (t - 2 * r) + "a" + r + "," + r + " 0 0 1 -" + r + "," + r + "h-" + (w - r) + "z";
  }

  /* Horizontal bars, one series. o.rows = [{label, value, text?}] */
  C.bars = function (host, o) {
    host.textContent = "";
    var max = o.max || Math.max.apply(null, o.rows.map(function (r) { return r.value; }));
    var text = function (r) { return r.text || fmt(r.value, o.digits) + (o.unit ? " " + o.unit : ""); };
    var pad = 14 + 7.4 * Math.max.apply(null, o.rows.map(function (r) { return text(r).length; }));
    mount(host, function (svg, W) {
      var rh = 42;
      o.rows.forEach(function (r, i) {
        var y = i * rh, w = Math.max(2, (W - pad) * r.value / max), txt = text(r);
        s("text", { x: 0, y: y + 14, "class": "lab" }, svg, r.label);
        s("path", { d: bar(0, y + 20, w, 14), fill: r.color || o.color || "var(--s1)" }, svg);
        s("text", { x: w + 6, y: y + 31, "class": "val" }, svg, txt);
        bindTip(s("rect", { x: 0, y: y, width: W, height: rh - 2, fill: "transparent" }, svg), null, [[txt, r.label, null]]);
      });
      return o.rows.length * rh;
    });
    if (o.table !== false) C.table(host, [o.head || "Item", o.unit || "Value"], o.rows.map(function (r) { return [r.label, r.text || fmt(r.value, o.digits)]; }));
  };

  /* Horizontal stacked bars with a legend. o.parts = [[name, colour]], o.rows = [{label, values: [..], note?}] */
  C.stack = function (host, o) {
    host.textContent = "";
    C.legend(host, o.parts);
    var max = o.max || Math.max.apply(null, o.rows.map(function (r) { return r.values.reduce(function (a, b) { return a + b; }, 0); }));
    mount(host, function (svg, W) {
      var rh = 46, pad = 84;
      o.rows.forEach(function (r, i) {
        var y = i * rh, x = 0, total = r.values.reduce(function (a, b) { return a + b; }, 0), last = -1;
        r.values.forEach(function (v, k) { if (v > 0) last = k; });
        s("text", { x: 0, y: y + 14, "class": "lab" }, svg, r.label);
        r.values.forEach(function (v, k) {
          if (v <= 0) return;
          var w = Math.max(1, (W - pad) * v / max - 2), vt = o.fmt(v);
          var node = k === last ? s("path", { d: bar(x, y + 20, w, 16), fill: o.parts[k][1] }, svg) : s("rect", { x: x, y: y + 20, width: w, height: 16, fill: o.parts[k][1] }, svg);
          bindTip(node, r.label, [[vt, o.parts[k][0], o.parts[k][1]], [fmt(100 * v / total) + "%", "of the total", null]]);
          x += w + 2;
        });
        s("text", { x: x + 4, y: y + 33, "class": "val" }, svg, r.note || o.fmt(total));
      });
      return o.rows.length * rh;
    });
    if (o.table !== false) C.table(host, [o.head || ""].concat(o.parts.map(function (p) { return p[0]; }), ["Total"]),
      o.rows.map(function (r) { return [r.label].concat(r.values.map(o.fmt), [o.fmt(r.values.reduce(function (a, b) { return a + b; }, 0))]); }));
  };

  /* Waterfall: first step is the base, the rest add to it. o.steps = [[label, delta]] */
  C.waterfall = function (host, o) {
    host.textContent = "";
    var total = o.steps.reduce(function (a, st) { return a + st[1]; }, 0);
    mount(host, function (svg, W) {
      var rh = 42, pad = 64, run = 0, k = (W - pad) / (total * 1.02);
      o.steps.concat([["Built", total, true]]).forEach(function (st, i) {
        var y = i * rh, base = i === 0 || st[2], x0 = base ? 0 : run * k, w = Math.max(2, st[1] * k);
        var txt = (base ? "" : "+") + fmt(st[1], base ? 0 : 1) + " " + o.unit;
        s("text", { x: 0, y: y + 14, "class": "lab" }, svg, st[0]);
        if (!base) s("rect", { x: 0, y: y + 26, width: x0, height: 1, fill: "var(--grid)" }, svg);
        s("path", { d: bar(x0, y + 20, w, 14), fill: base ? "var(--s1)" : "var(--s2)" }, svg);
        s("text", { x: x0 + w + 6, y: y + 31, "class": "val" }, svg, txt);
        bindTip(s("rect", { x: 0, y: y, width: W, height: rh - 2, fill: "transparent" }, svg), null, [[txt, st[0], null]]);
        if (!st[2]) run += st[1];
      });
      return (o.steps.length + 1) * rh;
    });
  };

  /* Histogram columns. o.bins = [[x0, count]], o.width = bin width, o.ref = {x, label} */
  C.columns = function (host, o) {
    host.textContent = "";
    if (o.legend) C.legend(host, o.legend);
    var n = o.bins.reduce(function (a, b) { return a + b[1]; }, 0), ymax = Math.max.apply(null, o.bins.map(function (b) { return b[1]; }));
    mount(host, function (svg, W) {
      var L = 8, R = 8, T = 22, B = 34, H = 220, x0 = o.bins[0][0], x1 = o.bins[o.bins.length - 1][0] + o.width;
      var X = function (v) { return L + (W - L - R) * (v - x0) / (x1 - x0); }, Y = function (v) { return T + (H - T - B) * (1 - v / ymax); };
      s("rect", { x: L, y: H - B, width: W - L - R, height: 1, fill: "var(--axis)" }, svg);
      ticks(x0, x1, W < 420 ? 4 : 6).forEach(function (t) { s("text", { x: X(t), y: H - B + 16, "class": "tick", "text-anchor": "middle" }, svg, fmt(t)); });
      s("text", { x: W / 2, y: H - 2, "class": "tick", "text-anchor": "middle" }, svg, o.xlabel);
      o.bins.forEach(function (b) {
        if (!b[1]) return;
        var w = Math.max(1, X(b[0] + o.width) - X(b[0]) - 2), y = Y(b[1]), ht = H - B - y, r = Math.min(3, w / 2, ht);
        var p = s("path", { d: "M" + X(b[0]) + "," + (H - B) + "v-" + (ht - r) + "a" + r + "," + r + " 0 0 1 " + r + ",-" + r + "h" + (w - 2 * r) + "a" + r + "," + r + " 0 0 1 " + r + "," + r + "v" + (ht - r) + "z", fill: b[0] + o.width <= o.ref.x ? "var(--s2)" : "var(--s1)" }, svg);
        bindTip(p, fmt(b[0]) + " to " + fmt(b[0] + o.width) + " " + o.unit, [[fmt(100 * b[1] / n, 1) + "%", "of runs", null], [fmt(b[1]), "runs", null]]);
      });
      s("rect", { x: X(o.ref.x), y: T - 8, width: 1, height: H - B - T + 8, fill: "var(--ink)" }, svg);
      s("text", { x: X(o.ref.x) + 5, y: T - 2, "class": "val" }, svg, o.ref.label);
      return H;
    });
    C.table(host, [o.xlabel, "Runs"], o.bins.filter(function (b) { return b[1]; }).map(function (b) { return [fmt(b[0]) + " to " + fmt(b[0] + o.width), fmt(b[1])]; }));
  };

  /* Lines with a crosshair. o = {x: [], series: [{name, color, values}], xlabel, unit, digits, xfmt, ymin, ymax, bands, refs, table} */
  C.lines = function (host, o) {
    host.textContent = "";
    if (o.series.length > 1) C.legend(host, o.series.map(function (q) { return [q.name, q.color]; }), true);
    var all = [].concat.apply([], o.series.map(function (q) { return q.values; })).concat((o.refs || []).map(function (r) { return r.y; }));
    var lo = o.ymin != null ? o.ymin : Math.min.apply(null, all), hi = o.ymax != null ? o.ymax : Math.max.apply(null, all);
    if (o.ymin == null) lo -= (hi - lo) * 0.08;
    if (o.ymax == null) hi += (hi - lo) * 0.08;
    var xfmt = o.xfmt || function (v) { return fmt(v); }, n = o.x.length;
    mount(host, function (svg, W) {
      var L = 46, R = o.series.length > 1 ? 14 : 14, T = 14, B = 40, H = Math.min(320, Math.max(230, W * 0.5)), xa = o.x[0], xb = o.x[n - 1];
      var X = function (v) { return L + (W - L - R) * (v - xa) / (xb - xa); }, Y = function (v) { return T + (H - T - B) * (1 - (v - lo) / (hi - lo)); };
      (o.bands || []).forEach(function (b) {
        s("rect", { x: X(b.x0), y: T, width: X(b.x1) - X(b.x0), height: H - T - B, fill: "var(--mute)", opacity: 0.13 }, svg);
        s("text", { x: (X(b.x0) + X(b.x1)) / 2, y: T + 13, "class": "tick", "text-anchor": "middle" }, svg, b.label);
      });
      ticks(lo, hi, 4).forEach(function (t) {
        s("rect", { x: L, y: Y(t), width: W - L - R, height: 1, fill: "var(--grid)" }, svg);
        s("text", { x: L - 6, y: Y(t) + 4, "class": "tick", "text-anchor": "end" }, svg, fmt(t, o.tickDigits));
      });
      s("rect", { x: L, y: H - B, width: W - L - R, height: 1, fill: "var(--axis)" }, svg);
      (o.xticks || ticks(xa, xb, W < 420 ? 4 : 7)).forEach(function (t) { s("text", { x: X(t), y: H - B + 16, "class": "tick", "text-anchor": "middle" }, svg, xfmt(t)); });
      s("text", { x: L + (W - L - R) / 2, y: H - 4, "class": "tick", "text-anchor": "middle" }, svg, o.xlabel);
      (o.refs || []).forEach(function (r) {
        s("rect", { x: L, y: Y(r.y), width: W - L - R, height: 1, fill: "var(--ink)" }, svg);
        s("text", { x: W - R, y: Y(r.y) - 5, "class": "val", "text-anchor": "end" }, svg, r.label);
      });
      o.series.forEach(function (q) {
        s("path", { d: q.values.map(function (v, i) { return (i ? "L" : "M") + X(o.x[i]).toFixed(1) + "," + Y(v).toFixed(1); }).join(""), fill: "none", stroke: q.color, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, svg);
      });
      (o.marks || []).forEach(function (mk) {
        s("circle", { cx: X(mk.x), cy: Y(mk.y), r: 5, fill: mk.color || "var(--ink)", stroke: "var(--card)", "stroke-width": 2 }, svg);
        s("text", { x: X(mk.x) + (X(mk.x) > W * 0.6 ? -9 : 9), y: Y(mk.y) - 9, "class": "val", "text-anchor": X(mk.x) > W * 0.6 ? "end" : "start" }, svg, mk.label);
      });
      var hair = s("rect", { x: 0, y: T, width: 1, height: H - T - B, fill: "var(--mute)", visibility: "hidden" }, svg);
      var dots = o.series.map(function (q) { return s("circle", { r: 4.5, fill: q.color, stroke: "var(--card)", "stroke-width": 2, visibility: "hidden" }, svg); });
      var hit = s("rect", { x: L, y: T, width: W - L - R, height: H - T - B, fill: "transparent", tabindex: 0, role: "img", "aria-label": o.label || "Line chart. Use the arrow keys to read values." }, svg), idx = -1;
      function at(i) {
        idx = Math.max(0, Math.min(n - 1, i));
        hair.setAttribute("x", X(o.x[idx])); hair.setAttribute("visibility", "visible");
        o.series.forEach(function (q, k) { dots[k].setAttribute("cx", X(o.x[idx])); dots[k].setAttribute("cy", Y(q.values[idx])); dots[k].setAttribute("visibility", "visible"); });
        var b = hit.getBoundingClientRect();
        showTip(b.left + X(o.x[idx]) - L, b.top + 6, (o.xname ? o.xname + " " : "") + xfmt(o.x[idx]),
          o.series.map(function (q) { return [fmt(q.values[idx], o.digits) + " " + o.unit, q.name, q.color]; }));
      }
      function off() { hair.setAttribute("visibility", "hidden"); dots.forEach(function (d) { d.setAttribute("visibility", "hidden"); }); hideTip(); }
      hit.addEventListener("pointermove", function (e) {
        var b = hit.getBoundingClientRect(), v = xa + (xb - xa) * (e.clientX - b.left) / b.width, best = 0;
        for (var i = 1; i < n; i++) if (Math.abs(o.x[i] - v) < Math.abs(o.x[best] - v)) best = i;
        at(best);
      });
      hit.addEventListener("pointerleave", off);
      hit.addEventListener("blur", off);
      hit.addEventListener("focus", function () { at(idx < 0 ? n - 1 : idx); });
      hit.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); at(idx + (e.key === "ArrowRight" ? 1 : -1)); } });
      return H;
    });
    if (o.table !== false) {
      var step = Math.max(1, Math.round(n / (o.tableRows || 14)));
      C.table(host, [o.xname || o.xlabel].concat(o.series.map(function (q) { return q.name + ", " + o.unit; })),
        o.x.map(function (v, i) { return [xfmt(v)].concat(o.series.map(function (q) { return fmt(q.values[i], o.digits); })); }).filter(function (_, i) { return i % step === 0 || i === n - 1; }));
    }
  };

  root.Charts = C;
})(this);
