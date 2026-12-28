// Gaussian splat viewer for the story stage. Bundled with esbuild into assets/y26/splat3d.js.
import { WebGLRenderer, Scene, PerspectiveCamera, Group } from 'three';
import { SplatMesh } from '@sparkjsdev/spark';

window.FroliqSplat = function (canvas, url, onReady) {
  const renderer = new WebGLRenderer({ canvas, antialias: false, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.5));
  const scene = new Scene();
  const cam = new PerspectiveCamera(32, 1, 0.1, 200);
  const turn = new Group(); scene.add(turn);
  const mesh = new SplatMesh({ url });
  turn.add(mesh);
  let on = false, ready = false, yaw = 0.6, yawTo = 0.6, tilt = 0.75, dist = 1, distTo = 1, touched = 0, last = 0;
  // always seen from outside the room: zoom stops well short of reading distance
  const FAR = 26, NEAR = 14;
  const clamp = (d) => Math.max(NEAR / FAR, Math.min(1.2, d));
  mesh.initialized.then(() => { ready = true; if (onReady) onReady(true); }).catch(() => { if (onReady) onReady(false); });

  const fingers = new Map(); let lx = 0, ly = 0, pinch = 0;
  const spread = () => { const p = [...fingers.values()]; return Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y); };
  canvas.addEventListener('pointerdown', (e) => { fingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); lx = e.clientX; ly = e.clientY; canvas.setPointerCapture(e.pointerId); if (fingers.size === 2) pinch = spread(); });
  canvas.addEventListener('pointermove', (e) => {
    if (!fingers.has(e.pointerId)) return;
    fingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); touched = performance.now();
    if (fingers.size === 2) { const d = spread(); if (pinch) distTo = clamp(distTo * pinch / d); pinch = d; return; }
    yawTo += (e.clientX - lx) * 0.01; tilt = Math.max(0.45, Math.min(1.4, tilt + (e.clientY - ly) * 0.006));
    lx = e.clientX; ly = e.clientY;
  });
  const up = (e) => { fingers.delete(e.pointerId); pinch = 0; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', (e) => { e.preventDefault(); touched = performance.now(); distTo = clamp(distTo * Math.exp(e.deltaY * 0.0016)); }, { passive: false });

  function frame(t) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.05, (t - last) / 1000 || 0); last = t;
    if (!on || !ready || document.hidden) return;
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
    if (canvas.width !== Math.round(w * renderer.getPixelRatio())) { renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
    if (t - touched > 2500) yawTo += dt * 0.12;
    yaw += (yawTo - yaw) * Math.min(1, dt * 8); dist += (distTo - dist) * Math.min(1, dt * 9);
    turn.rotation.y = yaw;
    const d = FAR * dist / Math.min(1, cam.aspect * 0.9);
    cam.position.set(0, Math.sin(tilt) * d, Math.cos(tilt) * d); cam.lookAt(0, 0.6, 0);
    renderer.render(scene, cam);
  }
  requestAnimationFrame(frame);
  return {
    show(v) { on = !!v; if (v) { dist = distTo = 1; tilt = 0.75; } },
    act(name) { touched = performance.now(); if (name === 'zoomin') distTo = clamp(distTo * 0.7); if (name === 'zoomout') distTo = clamp(distTo * 1.45); },
    get ready() { return ready; },
  };
};
