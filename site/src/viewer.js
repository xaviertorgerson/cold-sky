/* 3D viewer for the CAD exports. Loads one indexed mesh file per satellite, places the parts from the manifest,
   and blends between stowed, deployed and exploded states. Draws only when something changes. */
(function (root) {
  "use strict";

  function Viewer(host, man, opt) {
    var T = root.THREE, self = this;
    this.ok = false;
    if (!T) return;
    var canvas = document.createElement("canvas"), renderer;
    try { renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true }); } catch (e) { return; }
    renderer.setPixelRatio(Math.min(2, root.devicePixelRatio || 1));
    var scene = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, 0.01, 1e5), unit = man.unit === "m" ? 1 : 1;
    cam.up.set(0, 0, 1);
    scene.add(new T.AmbientLight(0xffffff, 0.5));
    scene.add(new T.HemisphereLight(0xffffff, 0x8791a0, 0.25));
    var sun = new T.DirectionalLight(0xffffff, 0.25); sun.position.set(0.35, 1, 0.55); scene.add(sun);
    var fill = new T.PointLight(0xffffff, 0.1); cam.add(fill); scene.add(cam);
    var lo = man.bbox_deployed[0], hi = man.bbox_deployed[1];
    var centre = new T.Vector3((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2);
    var radius = 0.5 * Math.sqrt(Math.pow(hi[0] - lo[0], 2) + Math.pow(hi[1] - lo[1], 2) + Math.pow(hi[2] - lo[2], 2));
    var st = { az: opt.view[0], el: opt.view[1], zoom: 1, s: opt.state == null ? 1 : opt.state, picked: null }, meshes = [], pending = false;
    var mats = {};
    function mat(c) { return mats[c] || (mats[c] = new T.MeshStandardMaterial({ color: man.colors[c], roughness: 0.72, metalness: 0.08, flatShading: true, side: T.DoubleSide })); }
    var hl = new T.MeshStandardMaterial({ color: 0xffd23f, roughness: 0.6, metalness: 0, flatShading: true, side: T.DoubleSide });

    function place() {
      var d = Math.min(1, st.s), e = Math.max(0, st.s - 1), tmp = new T.Matrix4(), acc = new T.Matrix4();
      meshes.forEach(function (m) {
        var it = m.userData.inst;
        acc.identity();
        (man.groups[it.group] || []).forEach(function (hg) {
          acc.multiply(tmp.makeTranslation(hg.p[0], hg.p[1], hg.p[2]));
          acc.multiply(tmp.makeRotationAxis(new T.Vector3(hg.axis[0], hg.axis[1], hg.axis[2]), hg.deg * (1 - d) * Math.PI / 180));
          acc.multiply(tmp.makeTranslation(-hg.p[0], -hg.p[1], -hg.p[2]));
        });
        if (it.stow) {
          var f = it.stow.min + (1 - it.stow.min) * d, a = it.stow.axis, o = it.stow.origin;
          acc.multiply(tmp.makeTranslation(o[0], o[1], o[2]));
          acc.multiply(tmp.makeScale(a[0] ? f : 1, a[1] ? f : 1, a[2] ? f : 1));
          acc.multiply(tmp.makeTranslation(-o[0], -o[1], -o[2]));
        }
        acc.multiply(m.userData.base);
        acc.premultiply(tmp.makeTranslation(it.explode[0] * e, it.explode[1] * e, it.explode[2] * e));
        m.matrix.copy(acc);
        m.matrixWorldNeedsUpdate = true;
      });
    }
    function frame() {
      pending = false;
      var w = host.clientWidth, h = Math.round(Math.min(w * (opt.aspect || 0.78), root.innerHeight * 0.7));
      if (canvas.width !== Math.round(w * renderer.getPixelRatio()) || canvas.height !== Math.round(h * renderer.getPixelRatio())) { renderer.setSize(w, h, false); canvas.style.width = "100%"; canvas.style.height = h + "px"; }
      cam.aspect = w / h;
      var dist = radius / Math.sin(cam.fov * Math.PI / 360) * (cam.aspect < 1 ? 1 / cam.aspect : 1) * (0.7 + 0.5 * Math.max(0, st.s - 1)) / st.zoom;
      var az = st.az * Math.PI / 180, el = st.el * Math.PI / 180;
      cam.position.set(centre.x + dist * Math.cos(el) * Math.cos(az), centre.y + dist * Math.cos(el) * Math.sin(az), centre.z + dist * Math.sin(el));
      cam.near = dist / 100; cam.far = dist * 10; cam.updateProjectionMatrix(); cam.lookAt(centre);
      place();
      renderer.render(scene, cam);
    }
    function draw() { if (!pending) { pending = true; root.requestAnimationFrame(frame); } }
    this.set = function (k, v) { st[k] = v; draw(); };
    this.view = function (az, el) { st.az = az; st.el = el; st.zoom = 1; draw(); };
    this.zoom = function (f) { st.zoom = Math.max(0.5, Math.min(6, st.zoom * f)); draw(); };

    /* pointer: mouse drags orbit both ways, touch drags turn left-right (the page keeps vertical scroll), pinch zooms */
    var pts = {}, moved = 0, pinch = 0;
    canvas.style.touchAction = "pan-y"; canvas.tabIndex = 0;
    canvas.setAttribute("role", "img"); canvas.setAttribute("aria-label", opt.label);
    canvas.addEventListener("pointerdown", function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; moved = 0; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointermove", function (e) {
      var p = pts[e.pointerId]; if (!p) return;
      var ids = Object.keys(pts), dx = e.clientX - p[0], dy = e.clientY - p[1];
      if (ids.length === 2) {
        pts[e.pointerId] = [e.clientX, e.clientY];
        var a = pts[ids[0]], b = pts[ids[1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (pinch) self.zoom(d / pinch);
        pinch = d; moved = 99; return;
      }
      moved += Math.abs(dx) + Math.abs(dy);
      st.az -= dx * 0.45;
      if (e.pointerType === "mouse") st.el = Math.max(-85, Math.min(85, st.el + dy * 0.35));
      pts[e.pointerId] = [e.clientX, e.clientY];
      draw();
    });
    function up(e) {
      if (pts[e.pointerId] && moved < 6 && opt.onPick) {
        var r = canvas.getBoundingClientRect(), ray = new T.Raycaster();
        ray.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1), cam);
        var hit = ray.intersectObjects(meshes)[0], inst = hit ? hit.object.userData.inst : null;
        meshes.forEach(function (m) { m.material = inst && m.userData.inst.label === inst.label ? hl : mat(m.userData.inst.color); });
        opt.onPick(inst); draw();
      }
      delete pts[e.pointerId]; pinch = 0;
    }
    canvas.addEventListener("pointerup", up); canvas.addEventListener("pointercancel", up);
    canvas.addEventListener("keydown", function (e) {
      var k = { ArrowLeft: [8, 0], ArrowRight: [-8, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key];
      if (k) { e.preventDefault(); st.az += k[0]; st.el = Math.max(-85, Math.min(85, st.el + k[1])); draw(); }
      if (e.key === "+" || e.key === "=") self.zoom(1.2);
      if (e.key === "-") self.zoom(1 / 1.2);
    });

    fetch(opt.path).then(function (r) { if (!r.ok) throw new Error(opt.path); return r.json(); })
      .then(function (parts) {
        var geo = {};
        Object.keys(parts).forEach(function (p) {
          var g = new T.BufferGeometry();
          g.setAttribute("position", new T.BufferAttribute(new Float32Array(parts[p].v), 3));
          g.setIndex(parts[p].i);
          geo[p] = g;
        });
        man.instances.forEach(function (it) {
          var m = new T.Mesh(geo[it.part], mat(it.color));
          m.matrixAutoUpdate = false;
          m.userData = { inst: it, base: new T.Matrix4().set(it.M[0], it.M[1], it.M[2], it.M[3], it.M[4], it.M[5], it.M[6], it.M[7], it.M[8], it.M[9], it.M[10], it.M[11], it.M[12], it.M[13], it.M[14], it.M[15]) };
          scene.add(m); meshes.push(m);
        });
        var img = host.querySelector("img"); if (img) img.remove();
        host.insertBefore(canvas, host.firstChild);
        self.ok = true;
        if (root.ResizeObserver) new ResizeObserver(draw).observe(host);
        draw();
        if (opt.onReady) opt.onReady();
      }).catch(function () { /* keep the still image */ });
  }

  root.Viewer = Viewer;
})(this);
