'use strict';
// Ursuppe – Bedienoberfläche: Info-Panel, Zeitleiste, Chronik, Meldungen.
(function () {
  const U = window.U;
  const { T, TYPES } = U;
  const $ = (id) => document.getElementById(id);

  function fmtTime(s) {
    s = Math.floor(s);
    const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
    return h > 0 ? `${h}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}` : `${m}:${String(sec).padStart(2, '0')}`;
  }
  function fmtShort(s) {
    const m = Math.floor(s / 60);
    return m >= 60 ? `${Math.floor(m / 60)} h ${m % 60} min` : m > 0 ? `${m} min` : `${Math.floor(s)} s`;
  }
  const css = (c, a) => `rgba(${(c[0] * 255) | 0},${(c[1] * 255) | 0},${(c[2] * 255) | 0},${a === undefined ? 1 : a})`;
  const speciesColor = (sp, a) => css(U.hsl(sp.hue, 0.7, 0.6), a);

  const HINTS = {
    look: 'Ziehen verschiebt, Mausrad zoomt, ein Klick wählt ein Lebewesen.',
    food: 'Gedrückt halten streut Nährstoffe.',
    light: 'Die Lampe folgt dem Zeiger. Grünzellen wachsen im Licht.',
    flow: 'Ziehen erzeugt eine Strömung in Zugrichtung.',
    rad: 'Klicken bestrahlt eine Gegend. Die Kinder der Getroffenen mutieren stärker.',
    seed: 'Klicken setzt ein Lebewesen aus.',
  };

  class UI {
    constructor(app) {
      this.app = app;
      this.lastInsp = 0;
      this.lastStats = 0;
      this.lastChart = 0;
      this.toastEls = [];
      this.chart = $('chart');
      this.portrait = $('portrait');
      this.bind();
      this.setHint('look');
      this.renderEvents();
    }

    bind() {
      const app = this.app;
      document.querySelectorAll('#speed button').forEach((b) => {
        b.addEventListener('click', () => app.setSpeed(+b.dataset.speed));
      });
      document.querySelectorAll('#tools .tool').forEach((b) => {
        b.addEventListener('click', () => app.setTool(b.dataset.tool));
      });
      $('inspClose').addEventListener('click', () => app.select(null));
      $('btnFollow').addEventListener('click', () => app.setFollow(!app.follow));
      $('btnClone').addEventListener('click', () => {
        if (!app.sel) return;
        app.cloneSource = { genome: U.cloneGenome(app.sel.genome), species: app.sel.species };
        app.setTool('seed');
        this.setHint('seed', 'Klicken setzt einen Klon von ' + this.speciesName(app.sel.species) + ' aus.');
      });
      $('btnFeed').addEventListener('click', () => {
        const o = app.sel;
        if (o && o.alive) app.world.dropFood(o.x, o.y, 14);
      });
      const panels = { btnSettings: 'settings', btnChronik: 'chronik' };
      for (const [btn, id] of Object.entries(panels)) {
        $(btn).addEventListener('click', () => this.togglePanel(id));
      }
      const sliders = [['pLight', 'light', 'vLight'], ['pTemp', 'temp', 'vTemp'], ['pMut', 'mut', 'vMut'], ['pSoup', 'soup', 'vSoup']];
      for (const [id, key, out] of sliders) {
        const el = $(id);
        el.value = app.world.params[key];
        const show = () => { $(out).textContent = Math.round(el.value * 100) + ' %'; };
        el.addEventListener('input', () => { app.world.params[key] = +el.value; show(); });
        show();
      }
      const q = $('pQuality');
      q.value = app.quality;
      const showQ = () => { $('vQuality').textContent = (+q.value).toFixed(1) + '×'; };
      q.addEventListener('input', () => { app.setQuality(+q.value); showQ(); });
      showQ();
      $('btnReset').addEventListener('click', () => { $('confirmReset').hidden = false; $('btnReset').hidden = true; });
      $('btnResetNo').addEventListener('click', () => { $('confirmReset').hidden = true; $('btnReset').hidden = false; });
      $('btnResetYes').addEventListener('click', () => {
        $('confirmReset').hidden = true; $('btnReset').hidden = false;
        app.newWorld();
      });
      $('btnTl').addEventListener('click', () => {
        const tl = $('timeline');
        const c = tl.classList.toggle('collapsed');
        $('btnTl').textContent = c ? 'Verlauf zeigen' : 'Verlauf ausblenden';
        $('btnTl').setAttribute('aria-expanded', String(!c));
      });
      $('eventList').addEventListener('click', (e) => {
        const li = e.target.closest('li[data-go]');
        if (li) this.goToEvent(this.app.world.events[+li.dataset.go]);
      });
      if (window.matchMedia('(max-width: 720px)').matches) {
        $('timeline').classList.add('collapsed');
        $('btnTl').textContent = 'Verlauf zeigen';
      }
    }

    syncSliders() {
      const p = this.app.world.params;
      for (const [id, key] of [['pLight', 'light'], ['pTemp', 'temp'], ['pMut', 'mut'], ['pSoup', 'soup']]) {
        $(id).value = p[key];
        $(id).dispatchEvent(new Event('input'));
      }
    }

    togglePanel(id) {
      const ids = ['settings', 'chronik'];
      const btn = { settings: 'btnSettings', chronik: 'btnChronik' };
      const open = $(id).hidden;
      for (const k of ids) { $(k).hidden = true; $(btn[k]).setAttribute('aria-pressed', 'false'); }
      if (open) {
        $(id).hidden = false;
        $(btn[id]).setAttribute('aria-pressed', 'true');
        $('inspector').hidden = true;
        if (id === 'chronik') this.renderEvents();
      } else if (this.app.sel) {
        $('inspector').hidden = false;
      }
    }
    closePanels() {
      for (const k of ['settings', 'chronik']) $(k).hidden = true;
      $('btnSettings').setAttribute('aria-pressed', 'false');
      $('btnChronik').setAttribute('aria-pressed', 'false');
    }

    setHint(tool, text) {
      const h = $('hint');
      h.textContent = text || HINTS[tool] || '';
      h.style.opacity = 1;
      clearTimeout(this._hintT);
      this._hintT = setTimeout(() => { h.style.opacity = 0; }, 6000);
    }

    speciesName(id) {
      const sp = this.app.world.species.get(id);
      return sp ? sp.name : 'unbekannte Art';
    }

    // ------------------------------------------------------------ Meldungen
    toast(e) {
      const labels = { milestone: 'Meilenstein', species: 'Neue Art', extinct: 'Ausgestorben', era: 'Neues Zeitalter', start: 'Beginn', info: 'Hinweis' };
      if (e.kind === 'species' && this.app.world.t < 30) return;
      const el = document.createElement('div');
      el.className = 'toast glass ' + e.kind;
      const small = document.createElement('small');
      small.textContent = labels[e.kind] || '';
      el.append(small, document.createTextNode(e.text.replace(/^(Neue Art|Ausgestorben): /, '')));
      el.addEventListener('click', () => this.goToEvent(e));
      $('toasts').append(el);
      this.toastEls.push(el);
      while (this.toastEls.length > 3) this.toastEls.shift().remove();
      setTimeout(() => {
        el.classList.add('out');
        setTimeout(() => { el.remove(); this.toastEls = this.toastEls.filter((x) => x !== el); }, 700);
      }, e.kind === 'milestone' || e.kind === 'era' ? 7000 : 4500);
      if (!$('chronik').hidden) this.renderEvents();
    }

    goToEvent(e) {
      if (!e) return;
      const w = this.app.world;
      let target = null;
      if (e.org) target = w.orgs.find((o) => o.id === e.org);
      if (!target && e.species) target = w.orgs.find((o) => o.species === e.species);
      if (target) { this.app.select(target); this.app.flyTo(target.x, target.y, Math.max(this.app.renderer.cam.zoom, 2.2)); }
      else if (e.x !== undefined) this.app.flyTo(e.x, e.y, Math.max(this.app.renderer.cam.zoom, 1.6));
    }

    renderEvents() {
      const list = $('eventList');
      const ev = this.app.world.events;
      list.textContent = '';
      for (let i = ev.length - 1; i >= 0; i--) {
        const e = ev[i];
        const li = document.createElement('li');
        const tm = document.createElement('time');
        tm.textContent = fmtTime(e.t);
        const tx = document.createElement('span');
        tx.className = e.kind;
        tx.textContent = e.text;
        li.append(tm, tx);
        if (e.org || e.species || e.x !== undefined) li.dataset.go = i;
        list.append(li);
      }
    }

    // ------------------------------------------------------------ Laufend
    update(now) {
      const app = this.app, w = app.world;
      if (now - this.lastStats > 250) {
        this.lastStats = now;
        const st = w.stats();
        $('sTime').textContent = fmtTime(w.t);
        $('sOrgs').textContent = st.orgs;
        $('sSpecies').textContent = st.species;
        $('sGen').textContent = st.gen;
        const era = $('era');
        const txt = w.era ? 'Zeitalter: ' + w.era.name : 'Ära der ersten Zellen';
        if (era.dataset.t !== txt) {
          era.dataset.t = txt;
          era.textContent = '';
          if (w.era) { era.append('Zeitalter: '); const b = document.createElement('b'); b.textContent = w.era.name; era.append(b); }
          else era.textContent = txt;
        }
        this.updateScale();
      }
      if (app.sel && now - this.lastInsp > 200) { this.lastInsp = now; this.updateInspector(); }
      if (now - this.lastChart > 1000) { this.lastChart = now; this.drawChart(); }
    }

    updateScale() {
      // 1 Welteinheit = 1 µm
      const z = this.app.renderer.cam.zoom;
      const steps = [10, 20, 50, 100, 200, 500, 1000];
      let best = steps[0];
      for (const s of steps) if (s * z <= 130) best = s;
      $('scaleBar').style.width = Math.round(best * z) + 'px';
      $('scaleText').textContent = best >= 1000 ? best / 1000 + ' mm' : best + ' µm';
    }

    showInspector(o) {
      if (!o) { $('inspector').hidden = true; return; }
      this.closePanels();
      $('inspector').hidden = false;
      this.drawPortrait(o);
      this.updateInspector();
    }

    statusOf(o) {
      const c = o.body.counts, w = this.app.world;
      const thr = 14 + 9 * o.body.n;
      if (o.flash > 0.35) return c[T.SPIKE] ? 'wehrt sich gegen einen Angreifer' : 'wird gerade angefressen';
      if (o.eatFx > 0.5) return 'frisst gerade';
      if (o.energy < thr * 0.12) return 'hungert';
      if (o.age > o.maxAge * 0.9) return 'ist alt geworden';
      if (o.energy > thr * 0.85) return 'bereitet die Teilung vor';
      if (c[T.EYE] && o.hasLook && c[T.FLAG]) return c[T.MOUTH] ? 'hat etwas im Blick und schwimmt los' : 'schwimmt zum Licht';
      if (c[T.FLAG]) return o.thrust > 0.5 ? 'schwimmt zügig umher' : 'paddelt gemächlich';
      if (c[T.PHOTO]) return w.lightAt(o.x, o.y) > 0.45 * w.params.light ? 'treibt im Licht und sammelt Energie' : 'treibt im Halbdunkel';
      return 'treibt mit der Strömung';
    }

    updateInspector() {
      const o = this.app.sel;
      if (!o) return;
      if (!o.alive) {
        $('iStatus').textContent = 'ist gestorben';
        $('iEnergyBar').style.width = '0%';
        $('iEnergy').textContent = '0';
        return;
      }
      const w = this.app.world;
      const sp = w.species.get(o.species);
      $('iName').textContent = sp ? sp.name : 'Namenlos';
      $('iLatin').textContent = sp ? sp.latin : '';
      $('iPop').textContent = sp ? `${sp.count} Tiere dieser Art` : '';
      $('iStatus').textContent = this.statusOf(o);
      const thr = 14 + 9 * o.body.n;
      $('iEnergy').textContent = `${o.energy.toFixed(1)} / ${thr}`;
      $('iEnergyBar').style.width = Math.min(100, (o.energy / thr) * 100) + '%';
      $('iCells').textContent = o.body.n;
      $('iAge').textContent = `${fmtShort(o.age)} von ${fmtShort(o.maxAge)}`;
      $('iGen').textContent = o.gen;
      $('iKids').textContent = o.kids;
      $('iSize').textContent = Math.round(o.body.rad * 2) + ' µm';
      const chips = $('iChips');
      const key = o.body.counts.join(',');
      if (chips.dataset.k !== key) {
        chips.dataset.k = key;
        chips.textContent = '';
        o.body.counts.forEach((n, t) => {
          if (!n) return;
          const ch = document.createElement('span');
          ch.className = 'chip';
          ch.title = TYPES[t].desc;
          const dot = document.createElement('i');
          dot.style.background = css(TYPES[t].col);
          const b = document.createElement('b');
          b.textContent = n + '×';
          ch.append(dot, b, document.createTextNode(TYPES[t].name));
          chips.append(ch);
        });
      }
      $('btnFollow').setAttribute('aria-pressed', String(this.app.follow));
    }

    drawPortrait(o) {
      const cv = this.portrait, ctx = cv.getContext('2d');
      const W = cv.width;
      ctx.clearRect(0, 0, W, W);
      const cells = o.body.cells;
      const scale = Math.min(9, (W * 0.36) / Math.max(o.body.rad, 8));
      const R = U.C.CELL_R * scale;
      const base = U.hsl(o.genome.h, 0.75, 0.55);
      ctx.save();
      ctx.translate(W / 2, W / 2);
      // Geißeln und Stacheln
      for (const c of cells) {
        if (c.t !== T.FLAG && c.t !== T.SPIKE) continue;
        const a = c.dist < 1 ? Math.PI : c.oa;
        const x = c.x * scale, y = c.y * scale;
        ctx.save();
        ctx.translate(x, y); ctx.rotate(a);
        if (c.t === T.FLAG) {
          ctx.strokeStyle = 'rgba(140,210,255,0.85)'; ctx.lineWidth = Math.max(1.2, R * 0.12);
          ctx.beginPath();
          for (let i = 0; i <= 20; i++) { const u = i / 20; ctx.lineTo(R * 0.7 + u * R * 3.4, Math.sin(u * 9) * R * 0.35 * u); }
          ctx.stroke();
        } else {
          ctx.fillStyle = 'rgba(210,160,255,0.85)';
          ctx.beginPath(); ctx.moveTo(R * 0.6, -R * 0.45); ctx.lineTo(R * 2.4, 0); ctx.lineTo(R * 0.6, R * 0.45); ctx.fill();
        }
        ctx.restore();
      }
      // Membran
      for (const c of cells) {
        const tc = TYPES[c.t].col;
        const col = [tc[0] * 0.62 + base[0] * 0.38, tc[1] * 0.62 + base[1] * 0.38, tc[2] * 0.62 + base[2] * 0.38];
        const x = c.x * scale, y = c.y * scale;
        const g = ctx.createRadialGradient(x - R * 0.3, y - R * 0.3, R * 0.1, x, y, R * 1.25);
        g.addColorStop(0, css(col, 0.55));
        g.addColorStop(0.75, css(col, 0.35));
        g.addColorStop(1, css(col, 0));
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(x, y, R * 1.25, 0, 6.2832); ctx.fill();
      }
      // Organellen
      for (const c of cells) {
        const x = c.x * scale, y = c.y * scale;
        ctx.beginPath();
        if (c.t === T.EYE) {
          ctx.fillStyle = '#dfe6ee'; ctx.arc(x, y, R * 0.75, 0, 6.2832); ctx.fill();
          ctx.beginPath(); ctx.fillStyle = '#2b8fd6'; ctx.arc(x + R * 0.15, y, R * 0.4, 0, 6.2832); ctx.fill();
          ctx.beginPath(); ctx.fillStyle = '#000'; ctx.arc(x + R * 0.15, y, R * 0.2, 0, 6.2832); ctx.fill();
        } else if (c.t === T.MOUTH) {
          ctx.fillStyle = '#e04662'; ctx.arc(x, y, R * 0.45, 0, 6.2832); ctx.fill();
          ctx.beginPath(); ctx.fillStyle = '#140006'; ctx.arc(x, y, R * 0.26, 0, 6.2832); ctx.fill();
        } else if (c.t === T.ARMOR) {
          ctx.fillStyle = 'rgba(255,170,70,0.9)';
          for (let i = 0; i < 6; i++) { const a = i * 1.0472 + 0.5236; ctx.lineTo(x + Math.cos(a) * R * 0.72, y + Math.sin(a) * R * 0.72); }
          ctx.fill();
        } else if (c.t === T.PHOTO) {
          ctx.fillStyle = 'rgba(90,240,110,0.9)';
          for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.ellipse(x + Math.cos(i * 2.1) * R * 0.35, y + Math.sin(i * 2.1) * R * 0.35, R * 0.25, R * 0.14, i, 0, 6.2832); ctx.fill(); }
        } else if (c.t === T.SPIKE) {
          ctx.fillStyle = 'rgba(220,160,255,0.9)'; ctx.arc(x, y, R * 0.25, 0, 6.2832); ctx.fill();
        } else if (c.t === T.FLAG) {
          ctx.fillStyle = 'rgba(150,220,255,0.9)'; ctx.arc(x, y, R * 0.2, 0, 6.2832); ctx.fill();
        }
      }
      ctx.restore();
    }

    // ------------------------------------------------------------ Zeitleiste
    drawChart() {
      const w = this.app.world;
      const cv = this.chart;
      if ($('timeline').classList.contains('collapsed')) { this.drawLegend([]); return; }
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const W = cv.clientWidth, H = cv.clientHeight;
      if (!W || !H) return;
      if (cv.width !== Math.round(W * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
      const ctx = cv.getContext('2d');
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      const S = w.samples.slice(-360);
      if (S.length < 2) { this.drawLegend([]); return; }
      // die stärksten Arten im sichtbaren Zeitraum
      const peak = new Map();
      for (const s of S) for (const [id, n] of s.s) peak.set(id, Math.max(peak.get(id) || 0, n));
      const top = [...peak.entries()].sort((a, b) => b[1] - a[1]).slice(0, 8).map((x) => x[0]);
      let maxN = 1;
      for (const s of S) maxN = Math.max(maxN, s.n);
      maxN = Math.ceil(maxN / 50) * 50;
      const left = 34, right = W - 4, top0 = 4, bottom = H - 4;
      const xs = (i) => left + (i / (S.length - 1)) * (right - left);
      const ys = (v) => bottom - (v / maxN) * (bottom - top0);
      // Gitter
      ctx.strokeStyle = 'rgba(150,215,205,0.10)';
      ctx.lineWidth = 1;
      ctx.fillStyle = 'rgba(143,169,165,0.9)';
      ctx.font = '10px "IBM Plex Mono", monospace';
      ctx.textBaseline = 'middle';
      for (const v of [0, maxN / 2, maxN]) {
        const y = Math.round(ys(v)) + 0.5;
        ctx.beginPath(); ctx.moveTo(left, y); ctx.lineTo(right, y); ctx.stroke();
        ctx.fillText(String(v), 2, Math.min(bottom - 4, Math.max(top0 + 4, y)));
      }
      // gestapelte Flächen
      const acc = new Float32Array(S.length);
      const layers = [...top, -1];
      for (const id of layers) {
        const vals = S.map((s) => {
          if (id === -1) {
            let o = 0;
            for (const [sid, n] of s.s) if (!top.includes(sid)) o += n;
            return o;
          }
          const f = s.s.find((x) => x[0] === id);
          return f ? f[1] : 0;
        });
        ctx.beginPath();
        for (let i = 0; i < S.length; i++) ctx.lineTo(xs(i), ys(acc[i] + vals[i]));
        for (let i = S.length - 1; i >= 0; i--) ctx.lineTo(xs(i), ys(acc[i]));
        ctx.closePath();
        const sp = w.species.get(id);
        ctx.fillStyle = id === -1 || !sp ? 'rgba(143,169,165,0.25)' : speciesColor(sp, 0.55);
        ctx.fill();
        for (let i = 0; i < S.length; i++) acc[i] += vals[i];
      }
      // Umriss der Gesamtzahl mit betontem Endpunkt
      ctx.strokeStyle = 'rgba(226,239,236,0.8)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      for (let i = 0; i < S.length; i++) ctx.lineTo(xs(i), ys(S[i].n));
      ctx.stroke();
      ctx.fillStyle = '#e2efec';
      ctx.beginPath(); ctx.arc(xs(S.length - 1), ys(S[S.length - 1].n), 2.5, 0, 6.2832); ctx.fill();
      // Zeitalter-Marken
      ctx.strokeStyle = 'rgba(243,184,103,0.6)';
      for (const e of w.events) {
        if (e.kind !== 'era' || e.t < S[0].t) continue;
        const i = ((e.t - S[0].t) / (S[S.length - 1].t - S[0].t)) * (S.length - 1);
        const x = Math.round(xs(i)) + 0.5;
        ctx.setLineDash([2, 3]);
        ctx.beginPath(); ctx.moveTo(x, top0); ctx.lineTo(x, bottom); ctx.stroke();
        ctx.setLineDash([]);
      }
      this.drawLegend(top.slice(0, 5));
    }

    drawLegend(ids) {
      const w = this.app.world;
      const el = $('legend');
      let list = ids.filter((id) => { const s = w.species.get(id); return s && s.count > 0; });
      if (!list.length) {
        list = [...w.species.values()].filter((s) => s.count > 0).sort((a, b) => b.count - a.count).slice(0, 4).map((s) => s.id);
      }
      const key = list.map((id) => id + ':' + (w.species.get(id).count)).join('|');
      if (el.dataset.k === key) return;
      el.dataset.k = key;
      el.textContent = '';
      for (const id of list) {
        const sp = w.species.get(id);
        const b = document.createElement('button');
        b.title = 'Ein Tier dieser Art zeigen';
        const sw = document.createElement('i');
        sw.style.background = speciesColor(sp);
        const n = document.createElement('span');
        n.textContent = sp.count;
        b.append(sw, document.createTextNode(sp.name), n);
        b.addEventListener('click', () => this.goToEvent({ species: id }));
        el.append(b);
      }
    }
  }

  U.UI = UI;
  U.fmtShort = fmtShort;
})();
