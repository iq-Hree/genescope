// Interactive 3D model of B-form DNA, built from the base pairs sent by Python.
//
// Real proportions (in angstroms): 3.4 rise per base pair, 10.5 pairs per
// right-handed turn, about 20 wide, with a wider major and a narrower minor
// groove. Purines (A, G) have two rings and pyrimidines (C, T) have one.
// Rings are drawn slightly simplified. This is a model of the geometry, not a
// structure prediction.

const RISE = 3.4, TWIST = (2 * Math.PI) / 10.5;
const HIGHLIGHT = '#A78BFA';
const NAMES = { A: 'adenine', T: 'thymine', G: 'guanine', C: 'cytosine', N: 'unknown' };
const FOV = 24;

// Streamlit may be hosted under a path, so find it from Streamlit's own script.
function staticUrl(file) {
  const own = [...document.scripts].map((s) => s.src).find((src) => src.includes('/static/js/'));
  const root = own ? own.slice(0, own.indexOf('/static/js/') + 1) : new URL('/', location.href).href;
  return root + 'app/static/' + file;
}

// Streamlit serves .js files as plain text, which browsers refuse to import.
// Reading the text and importing it as a Blob works on every host.
function loadThree() {
  window.__genescopeThree ??= fetch(staticUrl('three-0.170.0.module.min.js'))
    .then((r) => { if (!r.ok) throw new Error(`3D library: HTTP ${r.status}`); return r.text(); })
    .then((code) => import(URL.createObjectURL(new Blob([code], { type: 'text/javascript' }))))
    .catch((error) => { window.__genescopeThree = undefined; throw error; });
  return window.__genescopeThree;
}

export default function (component) {
  const { data, parentElement, setTriggerValue } = component;
  const host = parentElement.querySelector('.gx');
  if (host.controller) { host.controller.update(data); return host.controller.stop; }

  const $ = (selector) => host.querySelector(selector);
  const canvas = $('canvas'), still = $('.gx-still');
  const hero = host.dataset.mode === 'hero';
  const COLOUR = data.colours;   // shared with the charts, set in modules/config.py
  let pairs = data.pairs, first = data.first, selected = data.selected ?? 0;
  let rebuild = null, travelTo = selected, stopped = false, cleanup = () => {}, turn = 0;
  let wake = () => {};

  if (still) still.src = staticUrl(innerWidth < 760 ? 'helix-still-phone.webp' : 'helix-still.webp');
  host.querySelectorAll('[data-action]').forEach((b) => {
    b.onclick = () => setTriggerValue(b.dataset.action, true);
  });

  // --- Readout: ordinary HTML, so it also works without 3D. ---
  function describe() {
    const p = pairs[selected];
    if (!p) return;
    $('.gx-pos').textContent = `Base pair ${(first + selected).toLocaleString('en')}`;
    for (const [slot, base] of [['.gx-b1', p.b], ['.gx-b2', p.p]]) {
      $(slot).textContent = base;
      $(slot).style.setProperty('--base', COLOUR[base]);
    }
    const bonds = p.b === 'N' ? 'Pairing unknown' : 'GC'.includes(p.b) ? '3 hydrogen bonds' : '2 hydrogen bonds';
    $('.gx-names').textContent = `${NAMES[p.b]} and ${NAMES[p.p]}`.replace(/^./, (c) => c.toUpperCase());
    $('.gx-bonds').textContent = bonds;
    $('.gx-codon').textContent = p.codon ? `${p.codon}: ${p.aa}` : 'Incomplete codon';
    $('.gx-prev').disabled = selected === 0;
    $('.gx-next').disabled = selected === pairs.length - 1;
  }
  function select(index, travel) {
    index = Math.max(0, Math.min(pairs.length - 1, index));
    if (travel) travelTo = index;
    if (index !== selected) { selected = index; describe(); }
    wake();
  }
  $('.gx-prev').onclick = () => select(selected - 1, true);
  $('.gx-next').onclick = () => select(selected + 1, true);
  $('.gx-turn').onclick = () => { turn += Math.PI / 2; wake(); };
  describe();

  start().catch((error) => { console.warn('3D view is off:', error.message); host.classList.add('no-3d'); });

  async function start() {
    const THREE = await loadThree();
    if (stopped) return;
    const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
    renderer.toneMapping = THREE.NeutralToneMapping;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(FOV, 1, 1, 600);

    // Light: a small studio made of bright panels, then a key and a cyan rim.
    const studio = new THREE.Scene();
    const panel = (colour, power, w, h, x, y, z) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(colour).multiplyScalar(power), side: THREE.DoubleSide }));
      m.position.set(x, y, z); m.lookAt(0, 0, 0); studio.add(m);
    };
    studio.background = new THREE.Color('#0a1422');
    panel('#ffffff', 5, 10, 5, 0, 9, 4);
    panel('#cfe6ff', 3, 3, 12, -9, 1, 3);
    panel('#22D3EE', 2.5, 2, 12, 8, 0, -6);
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(studio, 0.03).texture;
    pmrem.dispose();
    scene.environmentIntensity = 0.8;
    const key = new THREE.DirectionalLight('#ffffff', 2.1); key.position.set(-3, 4, 6);
    const rim = new THREE.DirectionalLight('#22D3EE', 1.4); rim.position.set(4, 1, -5);
    scene.add(key, rim);
    // Far parts sink into the page colour, which gives depth without blur.
    scene.fog = new THREE.Fog('#07111F', 1, 2);

    const tilt = new THREE.Group(), spin = new THREE.Group(), slide = new THREE.Group();
    scene.add(tilt); tilt.add(spin); spin.add(slide);

    // --- Shapes ---
    const ring = (sides, radius) => {
      const shape = new THREE.Shape();
      for (let i = 0; i < sides; i++) {
        const a = (i / sides) * 2 * Math.PI;
        shape[i ? 'lineTo' : 'moveTo'](Math.cos(a) * radius, Math.sin(a) * radius);
      }
      shape.closePath();
      const g = new THREE.ExtrudeGeometry(shape, { depth: 0.5, bevelEnabled: true, bevelThickness: 0.16, bevelSize: 0.16, bevelSegments: 3 });
      g.translate(0, 0, -0.25); g.rotateX(-Math.PI / 2);   // lie flat, like stacked bases
      return g;
    };
    const HEX = ring(6, 1.35), PENT = ring(5, 1.15), ROD = new THREE.CylinderGeometry(1, 1, 1, 10), BEAD = new THREE.SphereGeometry(1.15, 20, 14);
    const gloss = (options) => new THREE.MeshPhysicalMaterial({ roughness: 0.38, clearcoat: 0.45, clearcoatRoughness: 0.3, ...options });
    const baseMaterial = gloss({}), strandA = gloss({ color: '#dbe5f0' }), strandB = gloss({ color: '#6f86a3' });
    const bondMaterial = new THREE.MeshBasicMaterial({ color: '#d5e2f0', transparent: true, opacity: 0.8 });
    const halo = new THREE.Mesh(new THREE.TorusGeometry(11.6, 0.13, 10, 96), new THREE.MeshBasicMaterial({ color: HIGHLIGHT }));
    halo.rotation.x = Math.PI / 2;
    slide.add(halo);

    const Y = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    const at = (i, x, z, lift = 0) => new THREE.Vector3(x, i * RISE + lift, z).applyAxisAngle(Y, i * TWIST);
    const matrix = new THREE.Matrix4(), quaternion = new THREE.Quaternion(), colour = new THREE.Color();
    // Backbones sit 148 degrees apart, which is what makes the two grooves unequal.
    const BX = 8.65, BZ = 2.5;
    let parts = [];

    rebuild = () => {
      parts.forEach((m) => { slide.remove(m); if (m.isInstancedMesh) m.dispose(); else m.geometry.dispose(); });
      parts = [];
      const hex = [], pent = [], rods = [], bonds = [], beadsA = [], beadsB = [];
      const place = (list, i, x, z, base, flip) => {
        quaternion.setFromAxisAngle(Y, i * TWIST + (flip ? Math.PI : 0));
        list.push([new THREE.Matrix4().compose(at(i, x, z), quaternion, one), base]);
      };
      const rod = (list, a, b, radius, base) => {
        const d = b.clone().sub(a), length = d.length();
        quaternion.setFromUnitVectors(Y, d.divideScalar(length));
        list.push([new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(0.5), quaternion, new THREE.Vector3(radius, length, radius)), base]);
      };
      pairs.forEach((p, i) => {
        for (const [side, base] of [[-1, p.b], [1, p.p]]) {
          const purine = base === 'A' || base === 'G';
          // Purine: a five-sided ring joined to a six-sided ring. Pyrimidine: one ring.
          if (purine) { place(pent, i, side * 3.15, 0.75, base, side < 0); place(hex, i, side * 1.15, 0.1, base, false); }
          else place(hex, i, side * 2.75, 0.4, base, false);
          rod(rods, at(i, side * (purine ? 4.1 : 3.9), 1.0), at(i, side * BX, BZ), 0.3, base);
          (side < 0 ? beadsA : beadsB).push([new THREE.Matrix4().compose(at(i, side * BX, BZ), quaternion.identity(), one), null]);
        }
        const count = p.b === 'N' ? 0 : 'GC'.includes(p.b) ? 3 : 2;
        // Bonds fill the gap between the larger and the smaller base.
        const s = p.b === 'A' || p.b === 'G' ? 1 : -1;
        for (let k = 0; k < count; k++) {
          const z = (k - (count - 1) / 2) * 0.75 + 0.2;
          rod(bonds, at(i, s * 0.1, z), at(i, s * 1.5, z), 0.1, null);
        }
      });
      const instances = (geometry, material, list) => {
        if (!list.length) return;
        const mesh = new THREE.InstancedMesh(geometry, material, list.length);
        list.forEach(([m, base], i) => { mesh.setMatrixAt(i, m); if (base) mesh.setColorAt(i, colour.set(COLOUR[base])); });
        mesh.frustumCulled = false; slide.add(mesh); parts.push(mesh);
      };
      instances(HEX, baseMaterial, hex); instances(PENT, baseMaterial, pent); instances(ROD, baseMaterial, rods);
      instances(ROD, bondMaterial, bonds); instances(BEAD, strandA, beadsA); instances(BEAD, strandB, beadsB);
      for (const [side, material] of [[-1, strandA], [1, strandB]]) {
        const points = [];
        for (let i = 0; i <= pairs.length - 1; i += 0.25) points.push(at(i, side * BX, BZ));
        if (points.length < 2) continue;
        const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), points.length * 3, 0.8, 12), material);
        slide.add(tube); parts.push(tube);
      }
    };
    rebuild();

    // --- Framing ---
    let width = 0, height = 0, ratio = Math.min(devicePixelRatio || 1, 2), pixels = 1;
    function fit() {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h) return;
      width = w; height = h;
      renderer.setPixelRatio(ratio); renderer.setSize(w, h, false);
      // The explorer box is wide, so it only leans on narrow phones.
      const small = hero ? innerWidth < 1024 : w / h < 1.4;
      // Choose how many angstroms fit in the canvas height, then derive distance.
      const view = hero ? (small ? 46 : w < 1100 ? 58 : 54) : (small ? 62 : 40);
      pixels = h / view;
      const distance = view / (2 * Math.tan((FOV * Math.PI) / 360));
      camera.position.z = distance; camera.aspect = w / h;
      const cx = hero ? (small ? 0.5 : 0.71) : 0.5, cy = 0.5;
      camera.setViewOffset(w, h, w / 2 - cx * w, h / 2 - cy * h, w, h);
      scene.fog.near = distance - 3; scene.fog.far = distance + 34;
      // Hero leans; the explorer lies flat so many pairs fit in a wide box.
      tilt.rotation.z = hero ? (small ? -0.95 : -0.52) : (small ? -1.1 : -Math.PI / 2 + 0.06);
      tilt.rotation.x = hero ? 0.16 : 0.1;
    }

    // --- Input: horizontal drag turns, vertical swipes still scroll the page. ---
    let angle = hero ? 0.5 : 0.2, velocity = 0, drag = null, moved = 0;
    const v = new THREE.Vector3();
    const project = (i) => {
      v.set(0, i * RISE, 0); slide.localToWorld(v); v.project(camera);
      return [((v.x + 1) / 2) * width, ((1 - v.y) / 2) * height];
    };
    function pick(event) {
      const box = canvas.getBoundingClientRect(), x = event.clientX - box.left, y = event.clientY - box.top;
      const [ax, ay] = project(0), [bx, by] = project(1);
      const dx = bx - ax, dy = by - ay, size = dx * dx + dy * dy;
      const index = Math.round(((x - ax) * dx + (y - ay) * dy) / size);
      const across = Math.abs((x - ax) * dy - (y - ay) * dx) / Math.sqrt(size);
      return across < 11.5 * pixels && index >= 0 && index < pairs.length ? index : -1;
    }
    const along = () => (Math.abs(Math.cos(tilt.rotation.z)) > 0.3 ? 'x' : 'y');
    canvas.onpointerdown = (e) => { drag = { x: e.clientX, y: e.clientY }; moved = 0; velocity = 0; canvas.setPointerCapture(e.pointerId); };
    canvas.onpointermove = (e) => {
      if (drag) {
        // A flat helix turns when dragged up or down; with touch it turns sideways,
        // so that a vertical swipe is always free to scroll the page.
        const flat = along() === 'y' && e.pointerType !== 'touch';
        const d = flat ? e.clientY - drag.y : e.clientX - drag.x;
        moved += Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y);
        velocity = d * 0.008; angle += velocity; turn = 0;
        drag = { x: e.clientX, y: e.clientY }; wake();
      } else if (e.pointerType === 'mouse') {
        const index = pick(e);
        canvas.style.cursor = index >= 0 ? 'pointer' : 'grab';
        if (index >= 0) select(index, false);
      }
    };
    canvas.onpointerup = (e) => { if (drag && moved < 6) { const i = pick(e); if (i >= 0) select(i, false); } drag = null; };
    canvas.onpointercancel = () => { drag = null; };

    // --- Frame loop: one eased value per movement, stopped when out of sight. ---
    const media = matchMedia('(prefers-reduced-motion: reduce)');
    let raf = 0, last = 0, time = 0, visible = true, lost = false, travel = travelTo, ringY = selected, scrolled = 0, slow = 0, seen = 0;
    function draw(dt) {
      const still = media.matches, ease = (speed) => (still ? 1 : 1 - Math.exp(-dt * speed));
      if (!drag) { angle += velocity; velocity *= still ? 0 : Math.exp(-dt * 4.5); }
      const step = turn * ease(4.2); angle += step; turn -= step;
      const goal = hero ? Math.min(1.2, Math.max(0, -host.getBoundingClientRect().top / Math.max(1, height))) : 0;
      scrolled += (goal - scrolled) * ease(6);
      travel += (travelTo - travel) * ease(4);
      ringY += (selected - ringY) * ease(10);
      if (!still) time += dt;
      const sway = still ? 0 : Math.sin(time * 0.45) * 0.07;
      spin.rotation.y = angle + sway + scrolled * 1.5 - travel * TWIST;
      slide.position.y = -travel * RISE - scrolled * 14;
      halo.position.y = ringY * RISE;
      scene.updateMatrixWorld();
      renderer.render(scene, camera);
    }
    function loop(now) {
      raf = 0;
      if (!visible || document.hidden || lost || stopped) return;
      const ms = last ? now - last : 16; last = now;
      draw(Math.min(ms / 1000, 0.05));
      // Lower the sharpness on slow devices. It never goes back up.
      if (++seen > 40 && ms < 250) slow = ms > 24 ? slow + 1 : Math.max(0, slow - 0.5);
      if (slow > 30 && ratio > 0.75) { ratio = Math.max(0.75, ratio * 0.8); slow = 0; seen = 0; fit(); draw(0); }
      if (!media.matches) raf = requestAnimationFrame(loop);
    }
    wake = () => { if (!raf && !stopped) { last = 0; raf = requestAnimationFrame(loop); } };

    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); lost = true; host.classList.remove('is-3d'); host.classList.add('no-3d'); });
    const sizes = new ResizeObserver(() => { fit(); if (width && !lost) draw(0); });
    const views = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; if (visible) wake(); }, { rootMargin: '80px' });
    const onScroll = () => { if (media.matches && visible) wake(); };
    cleanup = () => {
      cancelAnimationFrame(raf); sizes.disconnect(); views.disconnect();
      document.removeEventListener('visibilitychange', wake); document.removeEventListener('scroll', onScroll, true);
      parts.forEach((m) => (m.isInstancedMesh ? m.dispose() : m.geometry.dispose()));
      renderer.dispose();
    };
    fit();
    try { await renderer.compileAsync(scene, camera); } catch { /* compiles on first draw instead */ }
    if (stopped) { cleanup(); return; }
    draw(0);
    host.classList.add('is-3d');
    sizes.observe(canvas); views.observe(canvas);
    document.addEventListener('visibilitychange', wake);
    document.addEventListener('scroll', onScroll, { capture: true, passive: true });
    wake();
    host.snapshot = () => { draw(0); return canvas; };   // used once to make the still image
  }

  host.controller = {
    update(next) {
      if (JSON.stringify(next.pairs) === JSON.stringify(pairs) && next.first === first) return;
      pairs = next.pairs; first = next.first; selected = travelTo = Math.min(next.selected ?? 0, pairs.length - 1);
      describe(); rebuild?.(); wake();
    },
    stop() { stopped = true; cleanup(); host.controller = null; },
  };
  return host.controller.stop;
}
