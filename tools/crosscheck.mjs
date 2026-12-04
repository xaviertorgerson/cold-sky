// Compare the website's JavaScript model with the Python results in out/model.json.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const { CSM } = createRequire(import.meta.url)(path.join(root, "site/src/model.js"));
const m = JSON.parse(fs.readFileSync(path.join(root, "out/model.json"), "utf8"));
const P = m.params, R = P.ref, r = m.ref;
let bad = 0;
function check(name, js, py, tol) {
  const err = Math.abs(js - py) / Math.max(1e-9, Math.abs(py));
  const ok = err <= tol;
  if (!ok) bad++;
  console.log((ok ? "ok   " : "FAIL ") + name.padEnd(46) + String(+js.toPrecision(6)).padStart(12) + String(py).padStart(12));
}
const alt = R.altitude_km, bmin = r.orbit.beta_min, A = r.radiator.area, Q = r.Q_kw * 1e3;
check("Earth view, face-on", CSM.earthView(alt, 0), r.orbit.F_face, 1e-4);
check("Earth view, edge-on", CSM.earthView(alt, 90), r.orbit.F_edge, 1e-4);
const hot = CSM.sum(CSM.refEnv(R, alt, bmin, R.alpha_aged, R.eps_aged, R.earth_ir_hot, "avg", null, A));
check("Hot-case environment, W/m2", hot, r.radiator.env_hot, 1e-4);
check("Ideal area, m2", CSM.areaNeeded(Q, R.eps_new, R.eps_new * CSM.earthView(alt, 0) * R.earth_ir_mean + 10), r.radiator.bridge[0][1], 1e-4);
check("Required area, m2", CSM.areaNeeded(Q, R.eps_aged, hot) / (1 - R.pipes_lost) * (1 + R.margin), r.radiator.required, 1e-4);
check("Capacity, design case, kW", CSM.capacity(A * (1 - R.pipes_lost), R.eps_aged, hot) / 1e3, r.radiator.capacity_kw.design_case, 1e-4);
const d = r.builds.Design, E = P.econ;
const e = CSM.econ(E, R, { offrack: E.ground_off_rack_per_kw, life: R.life_years, build: E.build_target_per_kg, launch: 600, mass: d.total, noncomp: d.noncompute });
check("Ground bill, $", e.ground, m.econ.ground_7yr, 1e-4);
check("Break-even launch, $/kg", e.breakeven, m.econ.launch_breakeven, 1e-4);
const t = CSM.econ(E, R, { offrack: E.ground_off_rack_per_kw, life: R.life_years, build: E.build_today_per_kg, launch: 900, mass: d.total, noncomp: d.noncompute });
check("Orbit bill today, high, $", t.orbit, m.econ.today[1], 1e-4);
for (const c of m.forward.combos.filter((_, i) => i % 5 === 0)) {
  const sel = { launch: c[0], build: c[1], mass: c[2], ground: c[3] };
  let cross = 0;
  for (const y of m.forward.years) { const [o, g] = CSM.forwardCost(P, y, sel); if (o <= g) { cross = y; break; } }
  check("Crossover " + c.slice(0, 4).map((s) => s.slice(0, 8)).join("/"), cross, c[4] || 0, 0);
}
const F = P.pf, G = m.pf.geometry, th = m.pf.thermal;
check("Fin environment, edge-on, W/m2", CSM.sum(CSM.pfEnv(F, G, { attitude: "edge" })), th.env_edge_total, 1e-4);
check("Fin environment, face-on, W/m2", CSM.sum(CSM.pfEnv(F, G, { attitude: "face" })), th.env_face_total, 1e-4);
for (const [mode, cs] of Object.entries(th.modes)) {
  const p = cs.power, a = CSM.fin2d(F, G, [p / 2, p / 2], th.env_edge_total), py = cs.cases["Split across both modules"];
  check("Fin seat, " + mode + ", split, K", a.base[0] + 273.15, py.base[0] + 273.15, 1e-3);
  const b = CSM.fin2d(F, G, [Math.min(p, 75), Math.max(0, p - 75)], th.env_edge_total), py1 = cs.cases["One module carries the load"];
  check("Fin seat, " + mode + ", one module, K", Math.max(...b.base) + 273.15, Math.max(...py1.base) + 273.15, 1e-3);
}
console.log(bad ? bad + " mismatches" : "JavaScript and Python agree");
process.exit(bad ? 1 : 0);
