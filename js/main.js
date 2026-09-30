'use strict';
// Ursuppe – Start, Hauptschleife, Eingabe, Speichern.
(function () {
  const U = window.U;
  const $ = (id) => document.getElementById(id);
  const SAVE_KEY = 'ursuppe.welt.v1';
  const MAX_CATCHUP = 30 * 60; // höchstens 30 Minuten Simulationszeit nachholen

  const mobile = window.matchMedia('(max-width: 720px), (pointer: coarse)').matches;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function load() {
    try {
      const raw = localStorage.getItem(SAVE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (e) { return null; }
  }

  const app = {
    world: new U.World(),
    renderer: null,
    ui: null,
    speed: 1,
    tool: 'look',
    sel: null,
    follow: false,
    cloneSource: null,
    quality: mobile ? 1.25 : 1.5,
    camTarget: null,
    catchingUp: false,

    setSpeed(s) {
      this.speed = s;
      document.querySelectorAll('#speed button').forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.speed === s)));
    },
    setTool(t) {
      this.tool = t;
      if (t !== 'seed') this.cloneSource = null;
      document.querySelectorAll('#tools .tool').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.tool === t)));
      $('gl').className = 'tool-' + t;
      this.ui.setHint(t, t === 'seed' && this.cloneSource ? undefined : undefined);
    },
    select(o) {
      this.sel = o;
      if (!o) this.setFollow(false);
      this.ui.showInspector(o);
    },
    setFollow(f) {
      this.follow = f && !!this.sel;
      $('btnFollow').setAttribute('aria-pressed', String(this.follow));
    },
    flyTo(x, y, zoom) {
      this.camTarget = { x, y, zoom: zoom || this.renderer.cam.zoom };
    },
    setQuality(q) {
      this.quality = q;
      this.resize();
    },
    resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, this.quality);
      this.renderer.resize(window.innerWidth, window.innerHeight, dpr);
    },
    minZoom() { return Math.min(window.innerWidth, window.innerHeight) / (2.4 * U.C.DISH_R); },
    newWorld() {
      this.world.reset();
      this.select(null);
      this.renderer.cam.x = this.world.sun.x * 0.5; this.renderer.cam.y = this.world.sun.y * 0.5;
      this.renderer.cam.zoom = Math.min(window.innerWidth, window.innerHeight) / 900;
      this.ui.renderEvents();
      save();
    },
  };

  // ------------------------------------------------------------ Speichern
  function save() {
    if (app.catchingUp) return;
    try {
      const c = app.renderer.cam;
      localStorage.setItem(SAVE_KEY, JSON.stringify({ saved: Date.now(), cam: { x: c.x, y: c.y, zoom: c.zoom }, world: app.world.serialize() }));
    } catch (e) { /* Speicher voll oder gesperrt: Die Welt läuft trotzdem weiter */ }
  }

  // ------------------------------------------------------------ Start
  function start() {
    const canvas = $('gl');
    try {
      app.renderer = new U.Renderer(canvas, { mobile });
    } catch (e) {
      $('loadText').textContent = 'Dieser Browser kann die Grafik nicht darstellen (WebGL2 fehlt). Ein aktueller Chrome, Edge, Firefox oder Safari zeigt den Tropfen.';
      $('loadText').parentElement.classList.add('fail');
      console.error(e);
      return;
    }
    app.ui = new U.UI(app);
    app.resize();
    const cam = app.renderer.cam;
    cam.x = app.world.sun.x * 0.5; cam.y = app.world.sun.y * 0.5;
    cam.zoom = Math.min(window.innerWidth, window.innerHeight) / 900;

    const saved = load();
    let catchSteps = 0;
    if (saved && app.world.deserialize(saved.world)) {
      if (saved.cam) Object.assign(cam, saved.cam);
      const away = Math.max(0, (Date.now() - saved.saved) / 1000);
      catchSteps = Math.floor(Math.min(away, MAX_CATCHUP) / U.C.DT);
      app.ui.syncSliders();
      app.ui.renderEvents();
    }
    app.world.onEvent = (e) => { if (!app.catchingUp) app.ui.toast(e); };

    const begin = () => {
      $('loading').classList.add('done');
      requestAnimationFrame(frame);
    };
    if (catchSteps > 60) catchUp(catchSteps, begin);
    else begin();

    window.addEventListener('resize', () => app.resize());
    document.addEventListener('visibilitychange', () => { if (document.hidden) save(); });
    window.addEventListener('pagehide', save);
    setInterval(save, 15000);
    bindInput(canvas);
    window.__ursuppe = app;
    window.__diag = () => ({
      orgs: app.world.orgs.length, species: app.world.stats().species, t: app.world.t,
      glError: app.renderer.gl.getError(), fps: Math.round(fps), float: app.renderer.float,
    });
  }

  // Die Zeit, in der niemand zugeschaut hat, im Schnelldurchlauf nachholen
  function catchUp(steps, done) {
    const w = app.world;
    app.catchingUp = true;
    const t0 = performance.now(), budget = 5000;
    const before = { species: w.nextSpecies, births: w.births, events: w.events.length };
    let doneSteps = 0;
    const chunk = () => {
      const s = performance.now();
      while (doneSteps < steps && performance.now() - s < 40) { w.step(); doneSteps++; }
      const mins = Math.round((doneSteps * U.C.DT) / 60);
      $('loadText').textContent = `Während du weg warst, lief das Leben weiter … ${mins} min nachgeholt`;
      if (doneSteps < steps && performance.now() - t0 < budget) { requestAnimationFrame(chunk); return; }
      app.catchingUp = false;
      const secs = doneSteps * U.C.DT;
      const newEv = w.events.slice(before.events).filter((e) => e.kind === 'species' || e.kind === 'milestone').length;
      if (secs > 30) {
        app.ui.toast({ kind: 'info', text: `${U.fmtShort(secs)} sind vergangen. ${w.births - before.births} Geburten, ${newEv} neue Ereignisse in der Chronik.` });
      }
      done();
    };
    chunk();
  }

  // ------------------------------------------------------------ Schleife
  let last = performance.now(), acc = 0, fps = 60, saveCheck = 0;
  function frame(now) {
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    fps += (1 / Math.max(dt, 1e-3) - fps) * 0.05;
    const w = app.world;
    if (app.speed > 0) {
      acc += dt * app.speed;
      const s = performance.now();
      while (acc >= U.C.DT) {
        w.step();
        acc -= U.C.DT;
        if (performance.now() - s > 18) { acc = 0; break; }
      }
    }
    const cam = app.renderer.cam;
    if (app.sel && !app.sel.alive) {
      // Stirbt das gewählte Tier, bleibt das Panel kurz mit „ist gestorben" stehen
      if (!app._deadAt) app._deadAt = now;
      if (now - app._deadAt > 2500) { app._deadAt = 0; app.select(null); }
    } else app._deadAt = 0;
    if (app.follow && app.sel && app.sel.alive) {
      const k = 1 - Math.exp(-dt * 4);
      cam.x += (app.sel.x - cam.x) * k;
      cam.y += (app.sel.y - cam.y) * k;
    }
    if (app.camTarget) {
      const k = 1 - Math.exp(-dt * 3.5), t = app.camTarget;
      cam.x += (t.x - cam.x) * k; cam.y += (t.y - cam.y) * k;
      cam.zoom *= Math.pow(t.zoom / cam.zoom, k);
      if (Math.hypot(t.x - cam.x, t.y - cam.y) * cam.zoom < 1 && Math.abs(Math.log(t.zoom / cam.zoom)) < 0.01) app.camTarget = null;
    }
    clampCam();
    const animDt = dt * (app.speed === 0 ? 0.2 : reduced ? 0.35 : Math.min(app.speed, 2));
    app.renderer.render(w, animDt, app.sel);
    app.ui.update(now);
    saveCheck += dt;
    requestAnimationFrame(frame);
  }

  function clampCam() {
    const cam = app.renderer.cam, R = U.C.DISH_R * 1.05;
    cam.zoom = Math.max(app.minZoom(), Math.min(6, cam.zoom));
    const d = Math.hypot(cam.x, cam.y);
    if (d > R) { cam.x *= R / d; cam.y *= R / d; }
  }

  // ------------------------------------------------------------ Eingabe
  function bindInput(canvas) {
    const ptrs = new Map();
    let down = null, pinch = null, foodT = 0;
    const cam = () => app.renderer.cam;
    const toWorld = (e) => app.renderer.screenToWorld(e.clientX, e.clientY);

    canvas.addEventListener('contextmenu', (e) => e.preventDefault());
    canvas.addEventListener('pointerdown', (e) => {
      canvas.setPointerCapture(e.pointerId);
      ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      app.camTarget = null;
      if (ptrs.size === 2) {
        const [a, b] = [...ptrs.values()];
        pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 };
        down = null;
        return;
      }
      const pan = app.tool === 'look' || e.button === 1 || e.button === 2;
      down = { x: e.clientX, y: e.clientY, t: performance.now(), moved: 0, pan, lx: e.clientX, ly: e.clientY, lt: performance.now() };
      if (pan) canvas.classList.add('dragging');
      if (!pan) toolDown(e);
    });
    canvas.addEventListener('pointermove', (e) => {
      if (!ptrs.has(e.pointerId)) return;
      ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pinch && ptrs.size >= 2) {
        const [a, b] = [...ptrs.values()];
        const d = Math.hypot(a.x - b.x, a.y - b.y), mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
        const c = cam();
        c.x -= (mx - pinch.mx) / c.zoom; c.y -= (my - pinch.my) / c.zoom;
        zoomAt(mx, my, d / Math.max(pinch.d, 1));
        pinch = { d, mx, my };
        app.setFollow(false);
        return;
      }
      if (!down) return;
      const dx = e.clientX - down.lx, dy = e.clientY - down.ly;
      const now = performance.now(), dts = Math.max(0.008, (now - down.lt) / 1000);
      down.moved += Math.abs(dx) + Math.abs(dy);
      if (down.pan) {
        const c = cam();
        c.x -= dx / c.zoom; c.y -= dy / c.zoom;
        if (down.moved > 6) app.setFollow(false);
      } else toolMove(e, dx, dy, dts);
      down.lx = e.clientX; down.ly = e.clientY; down.lt = now;
    });
    const up = (e) => {
      ptrs.delete(e.pointerId);
      if (ptrs.size < 2) pinch = null;
      canvas.classList.remove('dragging');
      if (!down) return;
      const click = down.moved < 8 && performance.now() - down.t < 500;
      if (click) {
        const [x, y] = toWorld(e);
        if (app.tool === 'look' || down.pan) {
          const o = app.world.orgAt(x, y, 10 / cam().zoom);
          app.select(o);
        } else if (app.tool === 'rad') {
          const n = app.world.irradiate(x, y, 90);
          if (n) app.ui.setHint('rad', `${n} Lebewesen bestrahlt. Ihre Kinder mutieren eine Zeit lang viermal so stark.`);
        } else if (app.tool === 'seed') {
          if (app.cloneSource) {
            app.world.placeGenome(app.cloneSource.genome, x, y, app.cloneSource.species);
          } else {
            const o = app.world.seed(Math.random() < 0.6 ? U.T.PHOTO : U.T.MOUTH, x, y);
            app.world.fx.push({ k: 'birth', x: o.x, y: o.y, r: 8 });
          }
        }
      }
      down = null;
    };
    canvas.addEventListener('pointerup', up);
    canvas.addEventListener('pointercancel', up);

    function toolDown(e) {
      const [x, y] = toWorld(e);
      if (app.tool === 'food') { app.world.dropFood(x, y, 8); foodT = performance.now(); }
      if (app.tool === 'light') app.world.setSun(x, y);
    }
    function toolMove(e, dx, dy, dts) {
      const [x, y] = toWorld(e);
      if (app.tool === 'food' && performance.now() - foodT > 70) { app.world.dropFood(x, y, 3); foodT = performance.now(); }
      if (app.tool === 'light') app.world.setSun(x, y);
      if (app.tool === 'flow') {
        const z = cam().zoom;
        app.world.push(x, y, (dx / z / dts) * 0.6, (dy / z / dts) * 0.6);
        if (Math.random() < 0.5) app.renderer.spark(x, y, 20, [0.5, 0.8, 1.0], 0.8, 3, 0);
      }
    }
    function zoomAt(sx, sy, f) {
      const c = cam();
      const [wx, wy] = app.renderer.screenToWorld(sx, sy);
      c.zoom = Math.max(app.minZoom(), Math.min(6, c.zoom * f));
      const [nx, ny] = app.renderer.screenToWorld(sx, sy);
      if (!app.follow) { c.x += wx - nx; c.y += wy - ny; }
    }
    canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      app.camTarget = null;
      zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * (e.deltaMode === 1 ? 0.05 : 0.0015)));
    }, { passive: false });

    window.addEventListener('keydown', (e) => {
      if (e.target.closest && e.target.closest('input, textarea')) return;
      const tools = ['look', 'food', 'light', 'flow', 'rad', 'seed'];
      if (e.key >= '1' && e.key <= '6') app.setTool(tools[+e.key - 1]);
      else if (e.key === ' ') { e.preventDefault(); app.setSpeed(app.speed === 0 ? (app._lastSpeed || 1) : (app._lastSpeed = app.speed, 0)); }
      else if (e.key === 'Escape') { app.select(null); app.ui.closePanels(); }
      else if (e.key === 'f' && app.sel) app.setFollow(!app.follow);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
