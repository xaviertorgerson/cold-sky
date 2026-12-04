// Render one OpenSCAD part to STL with the WebAssembly build of OpenSCAD.
// usage: node render.mjs <dir with parts.scad + params.scad> <part name> <out.stl>
// With desktop OpenSCAD installed you can instead run:
//   openscad -D 'PART="name"' -o out.stl parts.scad
import { createOpenSCAD } from "openscad-wasm";
import fs from "node:fs";
import path from "node:path";

const [dir, part, out] = process.argv.slice(2);
const scad = await createOpenSCAD({ print: () => {}, printErr: () => {} });
const inst = scad.getInstance();
for (const f of ["parts.scad", "params.scad"]) inst.FS.writeFile("/" + f, fs.readFileSync(path.join(dir, f), "utf8"));
const rc = inst.callMain(["/parts.scad", "-D", `PART="${part}"`, "-o", "/out.stl"]);
if (rc !== 0) { console.error("openscad failed for", part, rc); process.exit(1); }
fs.writeFileSync(out, inst.FS.readFile("/out.stl"));
