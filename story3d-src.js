// The 3D stage on the Our 2026 story. Bundled into assets/y26/story3d.js:
//   npx esbuild story3d-src.js --bundle --minify --format=iife --outfile=assets/y26/story3d.js
// Models (all ours): the Vistra tour assistant, Faze, the gas turbine, and the Midlothian plant scan.
import {
  WebGLRenderer, Scene, PerspectiveCamera, AmbientLight, DirectionalLight, Group, Box3, Vector3,
  SRGBColorSpace, MathUtils, TextureLoader, NearestFilter, AnimationMixer, LoopOnce, LoopRepeat,
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// how each model sits on stage: which way it faces, how high the camera looks from, how big it is
const KIND = {
  assistant: { face: -Math.PI / 2, tilt: 0.06, size: 1.5, sway: 0.3 },
  faze: { face: 0, tilt: 0.06, size: 1.7, sway: 0.3 },
  turbine: { face: 0.6, tilt: 0.32, size: 2.3, sway: 0, spin: 0.25, wide: true },
  plant: { face: 0, tilt: 0.55, size: 3.4, sway: 0, spin: 0.1, wide: true, yaw0: -0.45 },
};

window.FroliqStage = function (canvas, sources, faces, onReady, quiet) {
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = SRGBColorSpace;
  const scene = new Scene();
  scene.add(new AmbientLight(0xffffff, 1.5));
  const key = new DirectionalLight(0xffffff, 2.4); key.position.set(-3, 5, 6); scene.add(key);
  const rim = new DirectionalLight(0x9b6bff, 1.6); rim.position.set(4, 2, -5); scene.add(rim);
  const cam = new PerspectiveCamera(30, 1, 0.01, 80);
  const loader = new GLTFLoader(), texLoader = new TextureLoader();
  const models = {};
  let now = null, yaw = 0.35, yawTo = 0.35, spin = 0, dragging = false, lastX = 0, lastY = 0, touched = 0;
  let zoom = 1, zoomTo = 1, tiltAdd = 0, pinch = 0;
  const fingers = new Map();
  const clampZoom = (z) => Math.max(0.22, Math.min(1.15, z));
  const X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), v = new Vector3();

  function tex(url, pixel) {
    const t = texLoader.load(url);
    t.colorSpace = SRGBColorSpace; t.flipY = false;
    if (pixel) { t.magFilter = NearestFilter; t.minFilter = NearestFilter; t.generateMipmaps = false; }
    return t;
  }
  // stretch a picture over exactly the part of the UV sheet a screen uses
  function fitToUV(mesh, t) {
    const uv = mesh.geometry.attributes.uv; let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9;
    for (let i = 0; i < uv.count; i++) { const a = uv.getX(i), b = uv.getY(i); u0 = Math.min(u0, a); u1 = Math.max(u1, a); v0 = Math.min(v0, b); v1 = Math.max(v1, b); }
    t.repeat.set(1 / (u1 - u0), 1 / (v1 - v0)); t.offset.set(-u0 / (u1 - u0), -v0 / (v1 - v0));
  }
  // The assistant's parts share one origin at the feet, so each turns around a pivot worked out from
  // its own shape: the shoulder for an arm, the neck for the head. In that model +X is forward, -Z is up.
  function pivot(obj, where) {
    const b = new Box3();
    obj.traverse((o) => { if (o.isMesh) { o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox); } });
    const c = b.getCenter(new Vector3());
    return where === 'top' ? new Vector3(c.x, c.y, b.min.z + (b.max.x - b.min.x) / 2) : new Vector3(c.x, c.y, b.max.z);
  }
  function lean(part, axis, angle) {
    if (!part) return;
    part.o.quaternion.setFromAxisAngle(axis, angle);
    part.o.position.copy(part.p).sub(v.copy(part.p).applyQuaternion(part.o.quaternion));
  }

  function build(name, g) {
    const k = KIND[name], m = { k, turn: new Group(), bob: new Group(), wave: 0, nod: 0 };
    const s = g.scene;
    s.traverse((o) => {
      if (!o.isMesh) return;
      o.frustumCulled = false;
      if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals();
    });
    const box = new Box3().setFromObject(s), c = box.getCenter(new Vector3()), size = box.getSize(new Vector3());
    s.position.sub(c);
    m.bob.scale.setScalar(k.size / (k.wide ? Math.max(size.x, size.z) : size.y));
    m.bob.rotation.y = k.face;
    m.bob.add(s); m.turn.add(m.bob); m.turn.visible = false; scene.add(m.turn);
    if (name === 'assistant') {
      m.faces = (faces.assistant || []).map((u) => tex(u, true)); m.faceAt = 0; m.faceT = 0;
      s.traverse((o) => {
        if (o.name === 'head_Mid') m.head = { o, p: pivot(o, 'bottom') };
        if (o.name === 'LArm_Mid') m.armL = { o, p: pivot(o, 'top') };
        if (o.name === 'RArm_Mid') m.armR = { o, p: pivot(o, 'top') };
        // the face screen: the same pixel faces the tour uses, on its green screen
        if (o.isMesh && o.material && o.material.name === 'blinn2' && m.faces.length) {
          m.faces.forEach((t) => fitToUV(o, t));
          o.material = o.material.clone(); o.material.map = m.faces[0]; o.material.color.setRGB(0.629, 0.735, 0.379, SRGBColorSpace); o.material.needsUpdate = true;
          m.screen = o.material;
        }
      });
      m.wave = 1;
    }
    if (name === 'faze') {
      m.mixer = new AnimationMixer(s); m.clips = {};
      g.animations.forEach((a) => {
        // walking stays on the spot: the page moves her, not the clip
        if (a.name === 'walk') a.tracks.forEach((tr) => { if (/Hips\.position$/.test(tr.name)) for (let i = 0; i < tr.values.length; i += 3) { tr.values[i] = tr.values[0]; tr.values[i + 2] = tr.values[2]; } });
        m.clips[a.name] = m.mixer.clipAction(a);
      });
      if (m.clips.idle) m.clips.idle.play();
      m.mixer.addEventListener('finished', (e) => { if (m.clips.idle) { m.clips.idle.reset().fadeIn(0.4).play(); e.action.fadeOut(0.4); } });
      m.faces = (faces.faze || []).map((u) => tex(u, true)); m.faceAt = 0; m.faceT = 0;
      s.traverse((o) => {
        if (o.isMesh && o.material && /screen/i.test(o.material.name) && m.faces.length) {
          m.faces.forEach((t) => fitToUV(o, t));
          o.material = o.material.clone(); o.material.map = m.faces[0]; o.material.color.set(0xffffff); o.material.needsUpdate = true;
          m.screen = o.material;
        }
      });
    }
    m.ready = true;
    return m;
  }
  function load(name) {
    if (models[name]) return;
    models[name] = { ready: false };
    const src = sources[name], done = (g) => { const was = now === name; models[name] = build(name, g); if (was) show(name); };
    if (typeof src === 'string') loader.load(src, done); else loader.parse(src, '', done);
  }
  function show(name) {
    now = name && sources[name] ? name : null;
    Object.keys(models).forEach((n) => { if (models[n].turn) models[n].turn.visible = n === now; });
    if (!now) return;
    load(now);
    const m = models[now];
    zoom = zoomTo = 1; tiltAdd = 0;
    if (m.ready) { yaw = yawTo = m.k.yaw0 == null ? 0.35 : m.k.yaw0; if (now === 'assistant') m.wave = 1; if (m.clips && m.clips.cheer && !quiet) play(m, 'cheer'); }
    if (onReady) onReady(!!m.ready);
  }
  function play(m, clip) {
    const a = m.clips && m.clips[clip]; if (!a) return;
    Object.values(m.clips).forEach((c) => { if (c !== a) c.fadeOut(0.3); });
    const loop = clip === 'idle' || clip === 'walk';
    a.reset().setLoop(loop ? LoopRepeat : LoopOnce, loop ? Infinity : 1).fadeIn(0.3).play();
  }

  // one finger or the mouse turns (and tips the big models), two fingers or the wheel zoom
  const spread = () => { const p = [...fingers.values()]; return Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y); };
  canvas.addEventListener('pointerdown', (e) => {
    fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    dragging = true; lastX = e.clientX; lastY = e.clientY; canvas.setPointerCapture(e.pointerId);
    if (fingers.size === 2) pinch = spread();
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    if (fingers.has(e.pointerId)) fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    touched = performance.now();
    if (fingers.size === 2) { const d = spread(); if (pinch) zoomTo = clampZoom(zoomTo * pinch / d); pinch = d; return; }
    yawTo += (e.clientX - lastX) * 0.012;
    const m = now && models[now];
    if (m && m.k && m.k.wide) tiltAdd = Math.max(-m.k.tilt + 0.08, Math.min(1.35 - m.k.tilt, tiltAdd + (e.clientY - lastY) * 0.008));
    lastX = e.clientX; lastY = e.clientY;
  });
  const up = (e) => { fingers.delete(e.pointerId); pinch = 0; if (!fingers.size) dragging = false; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); touched = performance.now(); zoomTo = clampZoom(zoomTo * Math.exp(e.deltaY * 0.0016)); }, { passive: false });

  function size(k) {
    const w = canvas.clientWidth, h = canvas.clientHeight, r = renderer.getPixelRatio();
    if (!w || !h) return false;
    if (canvas.width !== Math.round(w * r) || canvas.height !== Math.round(h * r)) {
      renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
    }
    // keep the whole model in frame on tall and on wide stages
    const half = k.wide ? k.size * 0.62 : 1.3;
    const d = zoom * half / Math.tan(MathUtils.degToRad(15)) / Math.min(1, cam.aspect * (k.wide ? 0.9 : 1.35));
    const tilt = k.tilt + tiltAdd;
    cam.position.set(0, Math.sin(tilt) * d, Math.cos(tilt) * d); cam.lookAt(0, 0, 0);
    return true;
  }

  let t0 = performance.now();
  (function loop(t1) {
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, (t1 - t0) / 1000); t0 = t1;
    const m = now && models[now];
    zoom += (zoomTo - zoom) * Math.min(1, dt * 9);
    if (!m || !m.ready || document.hidden || !size(m.k)) return;
    const t = t1 / 1000, k = m.k;
    if (k.spin) { if (!dragging && t1 - touched > 2500) yawTo += dt * k.spin; }
    else if (!dragging && t1 - touched > 2500) yawTo += (0.35 + Math.sin(t * 0.5) * k.sway - yawTo) * dt * 1.2;
    if (spin > 0) { const step = Math.min(spin, dt * 7); spin -= step; yawTo += step; yaw += step; }
    yaw += (yawTo - yaw) * Math.min(1, dt * 8);
    m.turn.rotation.y = yaw;
    if (now === 'assistant') {
      m.bob.position.y = Math.sin(t * 1.6) * 0.035;
      let aR = 0.06 + Math.sin(t * 1.6) * 0.05, aL = -aR, h = Math.sin(t * 0.9) * 0.05;
      if (m.wave > 0) { m.wave = Math.max(0, m.wave - dt / 2.2); const w = Math.sin((1 - m.wave) * Math.PI); aR = w * (2.3 + Math.sin(t * 11) * 0.35); }
      if (m.nod > 0) { m.nod = Math.max(0, m.nod - dt / 1.4); h = Math.sin((1 - m.nod) * Math.PI * 4) * 0.28 * Math.sin((1 - m.nod) * Math.PI); }
      lean(m.armR, X, -aR); lean(m.armL, X, -aL); lean(m.head, m.nod > 0 ? Y : X, h);
    }
    if (m.mixer) m.mixer.update(dt);
    {
      // a face screen: mostly one face, a blink now and then, a new face every few seconds
      if (m.screen) {
        m.faceT += dt;
        const blink = m.faces[1] && (m.faceT % 3.2) > 3.05;
        if (m.faceT > 6.4) { m.faceT = 0; m.faceAt = m.faceAt === 0 ? 2 + Math.floor(Math.random() * Math.max(1, m.faces.length - 2)) : 0; }
        const want = blink ? m.faces[1] : m.faces[m.faceAt] || m.faces[0];
        if (m.screen.map !== want) { m.screen.map = want; m.screen.needsUpdate = true; }
      }
    }
    renderer.render(scene, cam);
  })(t0);

  return {
    show,
    // a walk-on part: face a way for a few seconds, then drift back to the front
    look(a, ms) { yawTo = a; touched = performance.now() + (ms || 0) - 2500; },
    act(name) {
      const m = now && models[now]; if (!m || !m.ready) return;
      if (name === 'zoomin') { zoomTo = clampZoom(zoomTo * 0.62); touched = performance.now(); return; }
      if (name === 'zoomout') { zoomTo = clampZoom(zoomTo * 1.6); touched = performance.now(); return; }
      touched = 0;
      if (name === 'spin') spin = Math.PI * 2;
      if (name === 'wave') m.wave = 1;
      if (name === 'nod') m.nod = 1;
      if (m.clips && m.clips[name]) play(m, name);
      if (m.screen && name === 'face') { m.faceAt = 2 + ((m.faceAt - 1) % Math.max(1, m.faces.length - 2)); m.faceT = 0; }
    },
  };
};
