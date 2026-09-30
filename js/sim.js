'use strict';
// Ursuppe – Simulationskern.
// Lebewesen bestehen aus Zellen auf einem Sechseckgitter. Bauplan und Gehirn
// stehen im Genom, werden bei der Teilung kopiert und mutieren dabei.
(function (root) {
  const U = (root.U = root.U || {});

  // ---------------------------------------------------------------- Konstanten
  const T = { PHOTO: 0, MOUTH: 1, FLAG: 2, EYE: 3, ARMOR: 4, SPIKE: 5 };
  const NT = 6;
  const TYPES = [
    { key: 'photo', name: 'Grünzelle', desc: 'gewinnt Energie aus Licht', cost: 0.1, col: [0.32, 0.95, 0.5] },
    { key: 'mouth', name: 'Mundzelle', desc: 'frisst Nährstoffe und fremde Zellen', cost: 0.12, col: [1.0, 0.34, 0.46] },
    { key: 'flag', name: 'Geißel', desc: 'treibt das Wesen an', cost: 0.26, col: [0.36, 0.72, 1.0] },
    { key: 'eye', name: 'Auge', desc: 'sieht Futter und Feinde', cost: 0.24, col: [0.86, 0.88, 1.0] },
    { key: 'armor', name: 'Panzer', desc: 'hält Bisse ab', cost: 0.16, col: [1.0, 0.66, 0.26] },
    { key: 'spike', name: 'Stachel', desc: 'verletzt Angreifer', cost: 0.2, col: [0.8, 0.5, 1.0] },
  ];
  const TYPE_WEIGHTS = [0.24, 0.2, 0.18, 0.14, 0.12, 0.12];
  const DIRS = [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]];
  const C = {
    DISH_R: 1500,
    CELL_R: 6,
    SPACING: 10.2,
    MAX_ORG: 650,
    MAX_CELLS: 5200,
    MAX_NUT: 1400,
    DT: 1 / 30,
    MAX_GENES: 24,
    SPECIES_DIST: 4,
  };
  // Gehirn: 9 Eingänge, 6 verdeckte Neuronen, 2 Ausgänge (Schub, Drehung)
  const NI = 9, NH = 6, NO = 2;
  const W1 = 0, W2 = NH * NI, WD = NH * NI + NO * NH, NW = WD + NO * NI;

  // ------------------------------------------------------------------ Helfer
  const rand = Math.random;
  const rr = (a, b) => a + rand() * (b - a);
  const ri = (n) => (rand() * n) | 0;
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  function gauss() {
    let u = 0, v = 0;
    while (u === 0) u = rand();
    while (v === 0) v = rand();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.283185 * v);
  }
  function randType() {
    let x = rand();
    for (let i = 0; i < NT; i++) { x -= TYPE_WEIGHTS[i]; if (x <= 0) return i; }
    return 0;
  }
  const cellKey = (q, r) => (q + 64) * 256 + (r + 64);

  // ------------------------------------------------------------------- Genom
  function newBrain() {
    const w = new Array(NW);
    for (let i = 0; i < NW; i++) w[i] = i < WD ? rr(-0.35, 0.35) : rr(-0.1, 0.1);
    // Startwissen: auf Futter zu, vor Feinden weg. Die Evolution darf es verändern.
    w[WD + 0 * NI + 0] = 0.25;  // Grundschub
    w[WD + 0 * NI + 3] = 0.6;   // Futter nah -> schneller
    w[WD + 0 * NI + 6] = 1.1;   // Feind nah -> fliehen
    w[WD + 0 * NI + 7] = -0.2;
    w[WD + 1 * NI + 1] = 2.2;   // zum Futter drehen
    w[WD + 1 * NI + 4] = -2.2;  // vom Feind wegdrehen
    w[WD + 1 * NI + 8] = 0.4;   // etwas Pendeln
    return w;
  }
  function makeGenome(type, hue) {
    return { g: [{ p: -1, d: 0, t: type }], h: hue, b: newBrain(), o: rr(0.3, 1.5) };
  }
  function cloneGenome(G) {
    return { g: G.g.map((x) => ({ p: x.p, d: x.d, t: x.t })), h: G.h, b: G.b.slice(), o: G.o };
  }
  function mutate(G, rate) {
    const M = cloneGenome(G);
    let structural = false;
    if (rand() < 0.28 * rate && M.g.length < C.MAX_GENES) {
      M.g.push({ p: ri(M.g.length), d: ri(6), t: randType() });
      structural = true;
    }
    if (rand() < 0.1 * rate && M.g.length > 1) {
      const leaves = [];
      for (let i = 1; i < M.g.length; i++) if (!M.g.some((x) => x.p === i)) leaves.push(i);
      if (leaves.length) {
        const k = leaves[ri(leaves.length)];
        M.g.splice(k, 1);
        for (const x of M.g) if (x.p > k) x.p--;
        structural = true;
      }
    }
    if (rand() < 0.14 * rate) { M.g[ri(M.g.length)].t = randType(); structural = true; }
    if (rand() < 0.06 * rate && M.g.length > 1) { M.g[1 + ri(M.g.length - 1)].d = ri(6); structural = true; }
    for (let i = 0; i < NW; i++) if (rand() < 0.08 * rate) M.b[i] = clamp(M.b[i] + gauss() * 0.35, -4, 4);
    M.h = (M.h + gauss() * 0.01 * rate + 1) % 1;
    M.o = clamp(M.o + gauss() * 0.05 * rate, 0.1, 3);
    return { g: M, structural };
  }

  // Bauplan aus dem Genom auf das Sechseckgitter legen
  function buildBody(G) {
    const occ = new Map();
    const map = new Int16Array(G.g.length).fill(-1);
    const cells = [];
    for (let i = 0; i < G.g.length; i++) {
      const gn = G.g[i];
      let q = 0, r = 0;
      if (i > 0) {
        if (gn.p < 0 || gn.p >= i) continue;
        const pc = map[gn.p];
        if (pc < 0) continue;
        const d = DIRS[gn.d];
        q = cells[pc].q + d[0];
        r = cells[pc].r + d[1];
      }
      const k = cellKey(q, r);
      if (occ.has(k)) continue;
      occ.set(k, gn.t);
      map[i] = cells.length;
      cells.push({ q, r, t: gn.t, x: 0, y: 0, oa: 0, dist: 0 });
    }
    const n = cells.length;
    let cx = 0, cy = 0;
    for (const c of cells) {
      c.x = C.SPACING * (c.q + c.r * 0.5);
      c.y = C.SPACING * (c.r * 0.8660254);
      cx += c.x; cy += c.y;
    }
    cx /= n; cy /= n;
    let rad = 0, I = 0;
    const counts = new Array(NT).fill(0);
    for (const c of cells) {
      c.x -= cx; c.y -= cy;
      c.dist = Math.hypot(c.x, c.y);
      c.oa = Math.atan2(c.y, c.x);
      rad = Math.max(rad, c.dist);
      I += c.dist * c.dist + C.CELL_R * C.CELL_R;
      counts[c.t]++;
    }
    return { cells, n, counts, rad: rad + C.CELL_R, I, shape: occ };
  }
  function shapeDist(a, b) {
    let d = 0;
    for (const [k, t] of a) if (b.get(k) !== t) d++;
    for (const k of b.keys()) if (!a.has(k)) d++;
    return d;
  }

  // ------------------------------------------------------------------ Namen
  const PRE = [
    ['Grün', 'Licht', 'Blatt', 'Sonnen'],
    ['Schlund', 'Fress', 'Maul', 'Schnapp'],
    ['Geißel', 'Flitz', 'Wirbel', 'Ruder'],
    ['Aug', 'Späh', 'Blick', 'Seh'],
    ['Panzer', 'Schild', 'Schalen', 'Harnisch'],
    ['Stachel', 'Dorn', 'Nessel', 'Igel'],
  ];
  const MID = ['grün', 'schlund', 'flitz', 'aug', 'panzer', 'dorn'];
  const EPI = ['viridis', 'vorax', 'natans', 'oculata', 'loricata', 'spinosa'];
  const SYL = ['lu', 'mi', 'ra', 'xo', 've', 'ni', 'to', 'ci', 'phy', 'gla', 'bo', 'ze', 'ku', 'tha', 'mor', 'sil', 'dra', 'ae', 'po', 'cy'];
  const GEN_END = ['a', 'us', 'is', 'ium', 'ella', 'ops', 'ax'];
  const ROMAN = ['', '', ' II', ' III', ' IV', ' V', ' VI', ' VII', ' VIII', ' IX', ' X'];
  function pick(a) { return a[ri(a.length)]; }
  function speciesName(body, used) {
    const c = body.counts, n = body.n;
    const order = [0, 1, 2, 3, 4, 5].filter((t) => c[t] > 0).sort((a, b) => c[b] - c[a]);
    const d1 = order[0], d2 = order[1];
    const has = (t) => c[t] > 0;
    let suf;
    if (n === 1) suf = pick(['ling', 'chen', 'keim']);
    else if (n <= 4) suf = pick(['kugel', 'perle', 'tropfen', 'knospe']);
    else if (n <= 9) suf = has(T.MOUTH) && has(T.FLAG) ? pick(['jäger', 'räuber', 'flitzer']) : has(T.FLAG) ? pick(['schwimmer', 'tänzer', 'wurm']) : pick(['kolonie', 'traube', 'stern']);
    else suf = has(T.MOUTH) && has(T.FLAG) && has(T.EYE) ? pick(['drache', 'hai', 'fürst']) : pick(['koloss', 'riese', 'wal', 'qualle']);
    let base = pick(PRE[d1]);
    if (d2 !== undefined && rand() < 0.75) base = pick(PRE[d2]) + MID[d1];
    base += suf;
    const k = (used.get(base) || 0) + 1;
    used.set(base, k);
    const name = base + (k < ROMAN.length ? ROMAN[k] : ' ' + k);
    const latin = pick(SYL).replace(/^./, (s) => s.toUpperCase()) + pick(SYL) + pick(GEN_END) + ' ' + EPI[d1];
    return { name, latin };
  }

  // ------------------------------------------------------------ Raumraster
  class Grid {
    constructor(cs, cap) {
      this.cs = cs;
      this.off = C.DISH_R + cs;
      this.n = Math.ceil((2 * C.DISH_R + 2 * cs) / cs) + 1;
      this.head = new Int32Array(this.n * this.n);
      this.next = new Int32Array(cap);
    }
    clear() { this.head.fill(-1); }
    gx(v) { return clamp(((v + this.off) / this.cs) | 0, 0, this.n - 1); }
    add(i, x, y) {
      const b = this.gx(y) * this.n + this.gx(x);
      this.next[i] = this.head[b];
      this.head[b] = i;
    }
  }

  // ------------------------------------------------------------------- Welt
  const MILESTONES = [
    ['multi', (b) => b.n >= 2, 'Der erste Mehrzeller ist entstanden'],
    ['colony', (b) => b.n >= 5, 'Eine Kolonie aus fünf Zellen hält zusammen'],
    ['swim', (b) => b.counts[T.FLAG] > 0 && b.n >= 2, 'Erste Geißel: Das Leben lernt schwimmen'],
    ['eye', (b) => b.counts[T.EYE] > 0, 'Das erste Auge öffnet sich'],
    ['armor', (b) => b.counts[T.ARMOR] > 0, 'Der erste Panzer schützt vor Fressfeinden'],
    ['spike', (b) => b.counts[T.SPIKE] > 0, 'Erste Stacheln wehren Angreifer ab'],
    ['hunter', (b) => b.counts[T.MOUTH] > 0 && b.counts[T.FLAG] > 0 && b.counts[T.EYE] > 0, 'Der erste Jäger: Mund, Auge und Antrieb in einem Wesen'],
    ['animal', (b) => b.n >= 10 && b.counts[T.MOUTH] > 0 && b.counts[T.FLAG] > 0 && b.counts[T.EYE] > 0, 'Ein echtes Tierchen: zehn Zellen, die zusammen jagen'],
    ['giant', (b) => b.n >= 18, 'Ein Riese mit 18 Zellen treibt durch den Tropfen'],
  ];

  class World {
    constructor() {
      this.cellGrid = new Grid(16, C.MAX_CELLS + 800);
      this.nutGrid = new Grid(32, C.MAX_NUT);
      this.orgGrid = new Grid(160, C.MAX_ORG + 200);
      const cap = C.MAX_CELLS + 800;
      this.cx = new Float32Array(cap); this.cy = new Float32Array(cap);
      this.co = new Int32Array(cap); this.ct = new Int8Array(cap);
      this.nc = 0;
      this.LG = 24;
      this.light = new Float32Array(this.LG * this.LG);
      this.nut = {
        x: new Float32Array(C.MAX_NUT), y: new Float32Array(C.MAX_NUT),
        vx: new Float32Array(C.MAX_NUT), vy: new Float32Array(C.MAX_NUT),
        e: new Float32Array(C.MAX_NUT), age: new Float32Array(C.MAX_NUT), n: 0,
      };
      this._f = [0, 0];
      this.params = { light: 1, temp: 1, mut: 1, soup: 1 };
      this.reset();
    }

    reset() {
      this.t = 0; this.steps = 0;
      this.orgs = []; this.nextOrg = 1; this.nextSpecies = 1;
      this.species = new Map(); this.usedNames = new Map();
      this.nut.n = 0;
      this.sun = { x: -260, y: -180 };
      this.impulses = []; this.events = []; this.fx = [];
      this.milestones = {}; this.samples = [];
      this.era = null; this.eraCand = null; this.eraCandN = 0;
      this.births = 0; this.deaths = 0; this.maxGen = 0;
      this.sampleAcc = 0; this.keepAcc = 0; this.nutAcc = 0;
      this.seedSpecies = {};
      for (let i = 0; i < 70; i++) this.seed(i < 44 ? T.PHOTO : T.MOUTH);
      for (let i = 0; i < 500; i++) this.addNutrient(...this.randomPoint(0.95), 2.5);
      this.log('start', 'Ein Tropfen Ursuppe: Licht, Nährstoffe und die ersten Einzeller');
    }

    randomPoint(f) {
      const a = rand() * 6.2832, r = C.DISH_R * f * Math.sqrt(rand());
      return [Math.cos(a) * r, Math.sin(a) * r];
    }

    log(kind, text, extra) {
      const e = Object.assign({ t: this.t, kind, text }, extra || {});
      this.events.push(e);
      if (this.events.length > 120) this.events.shift();
      if (this.onEvent) this.onEvent(e);
    }

    // ------------------------------------------------------- Lebewesen
    makeOrg(genome, x, y, energy, gen, species) {
      const body = buildBody(genome);
      const o = {
        id: this.nextOrg++, genome, body, x, y, vx: 0, vy: 0,
        ang: rand() * 6.2832, av: 0, energy, age: 0,
        maxAge: (70 + 10 * body.n) * rr(0.8, 1.2),
        gen, species, alive: true, kids: 0, born: this.t,
        flash: 0, eatFx: 0, rad: 0, thrust: 0, turn: 0,
        lookX: 0, lookY: 0, hasLook: false, c0: -1, phase: rand() * 100,
      };
      return o;
    }

    seed(type, x, y) {
      if (x === undefined) [x, y] = this.randomPoint(0.85);
      let sid = this.seedSpecies[type];
      if (!sid || !this.species.has(sid)) sid = 0;
      const g = makeGenome(type, sid ? this.species.get(sid).hue + gauss() * 0.01 : type === T.PHOTO ? 0.36 : 0.95);
      const o = this.makeOrg(g, x, y, rr(8, 14), 0, sid);
      if (!sid) { this.newSpecies(o, 0, false); this.seedSpecies[type] = o.species; }
      this.orgs.push(o);
      return o;
    }

    placeGenome(genome, x, y, speciesId) {
      const o = this.makeOrg(cloneGenome(genome), x, y, 10 + 6 * genome.g.length, 0, speciesId);
      if (!this.species.has(speciesId)) this.newSpecies(o, 0, false);
      this.orgs.push(o);
      this.fx.push({ k: 'birth', x, y, r: o.body.rad });
      return o;
    }

    newSpecies(o, parentId, shiftHue) {
      if (shiftHue) o.genome.h = (o.genome.h + (rand() - 0.5) * 0.28 + 1) % 1;
      const id = this.nextSpecies++;
      const nm = speciesName(o.body, this.usedNames);
      this.species.set(id, {
        id, name: nm.name, latin: nm.latin, hue: o.genome.h, shape: o.body.shape,
        counts: o.body.counts.slice(), n: o.body.n, born: this.t, count: 0, peak: 0,
        dead: null, parent: parentId, notable: false, gen: o.gen, genome: cloneGenome(o.genome),
      });
      o.species = id;
      return id;
    }

    // ------------------------------------------------------- Umwelt
    lightAt(x, y) {
      const dx = x - this.sun.x, dy = y - this.sun.y;
      const d2 = dx * dx + dy * dy;
      const rim = Math.hypot(x, y) / C.DISH_R;
      const edge = rim > 0.85 ? 1 - (rim - 0.85) * 2.5 : 1;
      return this.params.light * (0.07 + 0.93 * Math.exp(-d2 / (2 * 620 * 620))) * Math.max(0.3, edge);
    }
    lightIdx(x, y) {
      const g = this.LG;
      const ix = clamp((((x + C.DISH_R) / (2 * C.DISH_R)) * g) | 0, 0, g - 1);
      const iy = clamp((((y + C.DISH_R) / (2 * C.DISH_R)) * g) | 0, 0, g - 1);
      return iy * g + ix;
    }
    flow(x, y) {
      const t = this.t, a = 0.0021, b = 0.0017, A = 2400;
      const sx = Math.sin(x * a + t * 0.07), cx = Math.cos(x * a + t * 0.07);
      const sy = Math.sin(y * b - t * 0.05), cyv = Math.cos(y * b - t * 0.05);
      // Stromfunktion psi = A sin(ax) cos(by) -> quellenfreie Strömung
      let fx = -A * b * sx * sy;
      let fy = -A * a * cx * cyv;
      for (const im of this.impulses) {
        const dx = x - im.x, dy = y - im.y;
        const w = Math.exp(-(dx * dx + dy * dy) / (2 * im.r * im.r)) * im.life;
        fx += im.dx * w; fy += im.dy * w;
      }
      this._f[0] = fx; this._f[1] = fy;
      return this._f;
    }
    addNutrient(x, y, e) {
      const N = this.nut;
      if (N.n >= C.MAX_NUT) return;
      const i = N.n++;
      N.x[i] = x; N.y[i] = y; N.vx[i] = gauss() * 4; N.vy[i] = gauss() * 4; N.e[i] = e; N.age[i] = rand() * 20;
    }

    // ------------------------------------------------------- Werkzeuge
    dropFood(x, y, n) {
      for (let i = 0; i < n; i++) {
        const a = rand() * 6.2832, r = Math.sqrt(rand()) * 40;
        this.addNutrient(x + Math.cos(a) * r, y + Math.sin(a) * r, 3);
      }
      this.fx.push({ k: 'food', x, y });
    }
    setSun(x, y) {
      const d = Math.hypot(x, y), m = C.DISH_R * 0.9;
      if (d > m) { x *= m / d; y *= m / d; }
      this.sun.x = x; this.sun.y = y;
    }
    push(x, y, dx, dy) {
      this.impulses.push({ x, y, dx: clamp(dx, -260, 260), dy: clamp(dy, -260, 260), r: 120, life: 1 });
      if (this.impulses.length > 48) this.impulses.shift();
    }
    irradiate(x, y, r) {
      let hit = 0;
      for (const o of this.orgs) {
        if ((o.x - x) ** 2 + (o.y - y) ** 2 < r * r) { o.rad = 14; hit++; }
      }
      this.fx.push({ k: 'rad', x, y, r });
      return hit;
    }
    orgAt(x, y, slack) {
      let best = null, bd = 1e9;
      for (const o of this.orgs) {
        const dx = x - o.x, dy = y - o.y, d = Math.hypot(dx, dy);
        if (d < o.body.rad + slack && d < bd) { bd = d; best = o; }
      }
      return best;
    }

    // ------------------------------------------------------- Schritt
    step() {
      const dt = C.DT;
      this.t += dt; this.steps++;
      for (const im of this.impulses) im.life -= dt * 0.45;
      this.impulses = this.impulses.filter((im) => im.life > 0);
      this.buildGrids();
      const think = (this.steps & 1) === 0;
      for (const o of this.orgs) this.updateOrg(o, dt, think);
      this.collide(dt);
      this.eatNutrients();
      this.updateNutrients(dt);
      this.lifecycle();
      this.environment(dt);
    }

    buildGrids() {
      const cg = this.cellGrid, og = this.orgGrid, ng = this.nutGrid;
      cg.clear(); og.clear(); ng.clear();
      this.light.fill(0);
      let k = 0;
      const orgs = this.orgs;
      for (let oi = 0; oi < orgs.length; oi++) {
        const o = orgs[oi];
        og.add(oi, o.x, o.y);
        const cs = Math.cos(o.ang), sn = Math.sin(o.ang);
        o.c0 = k;
        for (const c of o.body.cells) {
          const x = o.x + c.x * cs - c.y * sn, y = o.y + c.x * sn + c.y * cs;
          this.cx[k] = x; this.cy[k] = y; this.co[k] = oi; this.ct[k] = c.t;
          cg.add(k, x, y);
          if (c.t === T.PHOTO) this.light[this.lightIdx(x, y)]++;
          k++;
        }
      }
      this.nc = k;
      const N = this.nut;
      for (let i = 0; i < N.n; i++) ng.add(i, N.x[i], N.y[i]);
    }

    updateOrg(o, dt, think) {
      const P = this.params, B = o.body, n = B.n, cnt = B.counts, temp = P.temp;
      o.age += dt * temp;
      let cost = 0.04 * n;
      for (let t = 0; t < NT; t++) cost += cnt[t] * TYPES[t].cost;
      cost *= temp;
      if (cnt[T.PHOTO]) {
        const dens = this.light[this.lightIdx(o.x, o.y)];
        const shade = 1 / (1 + Math.max(0, dens - 2) * 0.3);
        o.energy += cnt[T.PHOTO] * 1.5 * this.lightAt(o.x, o.y) * shade * Math.sqrt(temp) * dt;
      }
      if (think) this.think(o);
      const nF = cnt[T.FLAG];
      if (nF > 0) {
        const acc = o.thrust * nF * 150 / n * Math.sqrt(temp);
        o.vx += Math.cos(o.ang) * acc * dt;
        o.vy += Math.sin(o.ang) * acc * dt;
        cost += nF * o.thrust * 0.3 * temp;
        const target = o.turn * 2.4 * Math.min(1, (nF * 2) / (Math.sqrt(n) + 1));
        o.av += (target - o.av) * (1 - Math.exp(-4 * dt));
      } else {
        o.av += gauss() * 0.4 * dt;
      }
      o.vx += gauss() * 9 * dt; o.vy += gauss() * 9 * dt;
      const drag = Math.exp(-2.2 * dt);
      o.vx *= drag; o.vy *= drag; o.av *= Math.exp(-1.2 * dt);
      const f = this.flow(o.x, o.y);
      o.x += (o.vx + f[0]) * dt;
      o.y += (o.vy + f[1]) * dt;
      o.ang += o.av * dt;
      const d = Math.hypot(o.x, o.y), lim = C.DISH_R - o.body.rad;
      if (d > lim) {
        const nx = o.x / d, ny = o.y / d;
        o.x = nx * lim; o.y = ny * lim;
        const vn = o.vx * nx + o.vy * ny;
        if (vn > 0) { o.vx -= 1.6 * vn * nx; o.vy -= 1.6 * vn * ny; }
      }
      o.energy -= cost * dt;
      const cap = (14 + 9 * n) * 1.4;
      if (o.energy > cap) o.energy = cap;
      o.flash *= Math.exp(-5 * dt);
      o.eatFx *= Math.exp(-3 * dt);
      if (o.rad > 0) o.rad -= dt;
    }

    think(o) {
      const B = o.body, cnt = B.counts, n = B.n;
      let fs = 0, fc = 0, fp = 0, ts = 0, tc = 0, tp = 0;
      o.hasLook = false;
      if (cnt[T.EYE] > 0) {
        const range = 110 + 45 * Math.min(cnt[T.EYE], 4);
        let fx = 0, fy = 0, fd = range, tx = 0, ty = 0, td = range;
        const og = this.orgGrid, cs = og.cs;
        const g0x = og.gx(o.x - range), g1x = og.gx(o.x + range);
        const g0y = og.gx(o.y - range), g1y = og.gx(o.y + range);
        const hunter = cnt[T.MOUTH] > 0;
        for (let gy = g0y; gy <= g1y; gy++) for (let gx = g0x; gx <= g1x; gx++) {
          for (let j = og.head[gy * og.n + gx]; j >= 0; j = og.next[j]) {
            const p = this.orgs[j];
            if (!p || p === o || p.species === o.species || !p.alive) continue;
            const d = Math.hypot(p.x - o.x, p.y - o.y) - p.body.rad;
            if (hunter && d < fd && p.body.n <= n * 1.3) { fd = d; fx = p.x; fy = p.y; }
            if (d < td && p.body.counts[T.MOUTH] > 0 && p.body.n >= n * 0.6) { td = d; tx = p.x; ty = p.y; }
          }
        }
        void cs;
        if (hunter) {
          const nr = Math.min(range, 170), ng = this.nutGrid, N = this.nut;
          const a0 = ng.gx(o.x - nr), a1 = ng.gx(o.x + nr), b0 = ng.gx(o.y - nr), b1 = ng.gx(o.y + nr);
          for (let gy = b0; gy <= b1; gy++) for (let gx = a0; gx <= a1; gx++) {
            for (let j = ng.head[gy * ng.n + gx]; j >= 0; j = ng.next[j]) {
              const d = Math.hypot(N.x[j] - o.x, N.y[j] - o.y);
              if (d < fd) { fd = d; fx = N.x[j]; fy = N.y[j]; }
            }
          }
        } else if (this.lightAt(o.x, o.y) < 0.85 * this.params.light) {
          fx = this.sun.x; fy = this.sun.y; fd = range * 0.5;
        }
        if (fd < range) {
          const a = Math.atan2(fy - o.y, fx - o.x) - o.ang;
          fs = Math.sin(a); fc = Math.cos(a); fp = 1 - fd / range;
          o.lookX = fx; o.lookY = fy; o.hasLook = true;
        }
        if (td < range) {
          const a = Math.atan2(ty - o.y, tx - o.x) - o.ang;
          ts = Math.sin(a); tc = Math.cos(a); tp = 1 - td / range;
          if (!o.hasLook || tp > fp) { o.lookX = tx; o.lookY = ty; o.hasLook = true; }
        }
      }
      const inp = this._inp || (this._inp = new Float32Array(NI));
      const hid = this._hid || (this._hid = new Float32Array(NH));
      inp[0] = 1; inp[1] = fs; inp[2] = fc; inp[3] = fp; inp[4] = ts; inp[5] = tc; inp[6] = tp;
      inp[7] = clamp(o.energy / (14 + 9 * n), 0, 1.5);
      inp[8] = Math.sin(this.t * o.genome.o + o.phase);
      const w = o.genome.b;
      for (let j = 0; j < NH; j++) {
        let s = 0;
        for (let i = 0; i < NI; i++) s += w[W1 + j * NI + i] * inp[i];
        hid[j] = Math.tanh(s);
      }
      for (let k = 0; k < NO; k++) {
        let s = 0;
        for (let j = 0; j < NH; j++) s += w[W2 + k * NH + j] * hid[j];
        for (let i = 0; i < NI; i++) s += w[WD + k * NI + i] * inp[i];
        const v = Math.tanh(s);
        if (k === 0) o.thrust = (v + 1) * 0.5; else o.turn = v;
      }
    }

    collide(dt) {
      const cg = this.cellGrid, X = this.cx, Y = this.cy, CO = this.co, CT = this.ct;
      const R2 = C.CELL_R * 2 * 0.92, R22 = R2 * R2;
      const orgs = this.orgs, temp = this.params.temp;
      for (let i = 0; i < this.nc; i++) {
        const xi = X[i], yi = Y[i], oi = CO[i];
        const gx = cg.gx(xi), gy = cg.gx(yi);
        for (let by = gy - 1; by <= gy + 1; by++) {
          if (by < 0 || by >= cg.n) continue;
          for (let bx = gx - 1; bx <= gx + 1; bx++) {
            if (bx < 0 || bx >= cg.n) continue;
            for (let j = cg.head[by * cg.n + bx]; j >= 0; j = cg.next[j]) {
              if (j <= i || CO[j] === oi) continue;
              const dx = X[j] - xi, dy = Y[j] - yi, d2 = dx * dx + dy * dy;
              if (d2 >= R22 || d2 < 1e-6) continue;
              const d = Math.sqrt(d2), nx = dx / d, ny = dy / d, ov = R2 - d;
              const A = orgs[oi], B = orgs[CO[j]];
              const mA = A.body.n, mB = B.body.n, mt = mA + mB;
              const k = ov * 14;
              A.vx -= nx * k / mA; A.vy -= ny * k / mA;
              B.vx += nx * k / mB; B.vy += ny * k / mB;
              A.x -= nx * ov * 0.5 * mB / mt; A.y -= ny * ov * 0.5 * mB / mt;
              B.x += nx * ov * 0.5 * mA / mt; B.y += ny * ov * 0.5 * mA / mt;
              const rAx = xi - A.x, rAy = yi - A.y, rBx = X[j] - B.x, rBy = Y[j] - B.y;
              A.av -= (rAx * ny - rAy * nx) * k * 0.3 / A.body.I;
              B.av += (rBx * ny - rBy * nx) * k * 0.3 / B.body.I;
              if (A.species !== B.species) {
                this.interact(CT[i], CT[j], A, B, dt, temp);
                this.interact(CT[j], CT[i], B, A, dt, temp);
              }
            }
          }
        }
      }
    }

    interact(ta, tb, A, B, dt, temp) {
      if (ta === T.MOUTH && B.energy > 0) {
        const rate = tb === T.ARMOR ? 1.2 : 8;
        const amt = Math.min(B.energy, rate * dt * temp);
        B.energy -= amt; A.energy += amt * 0.85;
        B.flash = 1; A.eatFx = 1;
      }
      if (tb === T.SPIKE && A.body.counts[T.MOUTH] > 0) {
        A.energy -= 5 * dt * temp;
        A.flash = Math.max(A.flash, 0.7);
      }
    }

    eatNutrients() {
      const ng = this.nutGrid, N = this.nut, reach = C.CELL_R + 7, r2 = reach * reach;
      for (let i = 0; i < this.nc; i++) {
        if (this.ct[i] !== T.MOUTH) continue;
        const x = this.cx[i], y = this.cy[i];
        const gx = ng.gx(x), gy = ng.gx(y);
        for (let by = gy - 1; by <= gy + 1; by++) for (let bx = gx - 1; bx <= gx + 1; bx++) {
          if (bx < 0 || by < 0 || bx >= ng.n || by >= ng.n) continue;
          for (let j = ng.head[by * ng.n + bx]; j >= 0; j = ng.next[j]) {
            if (N.e[j] <= 0) continue;
            const dx = N.x[j] - x, dy = N.y[j] - y;
            if (dx * dx + dy * dy < r2) {
              const o = this.orgs[this.co[i]];
              o.energy += N.e[j] * 0.9; o.eatFx = 1;
              N.e[j] = -1;
            }
          }
        }
      }
    }

    updateNutrients(dt) {
      const N = this.nut, drag = Math.exp(-1.5 * dt), R = C.DISH_R - 8;
      let w = 0;
      for (let i = 0; i < N.n; i++) {
        if (N.e[i] <= 0) continue;
        N.age[i] += dt;
        if (N.age[i] > 110) continue;
        let vx = (N.vx[i] + gauss() * 10 * dt) * drag, vy = (N.vy[i] + gauss() * 10 * dt) * drag;
        const f = this.flow(N.x[i], N.y[i]);
        let x = N.x[i] + (vx + f[0]) * dt, y = N.y[i] + (vy + f[1]) * dt;
        const d = Math.hypot(x, y);
        if (d > R) { x *= R / d; y *= R / d; vx *= -0.5; vy *= -0.5; }
        N.x[w] = x; N.y[w] = y; N.vx[w] = vx; N.vy[w] = vy; N.e[w] = N.e[i]; N.age[w] = N.age[i];
        w++;
      }
      N.n = w;
    }

    lifecycle() {
      const P = this.params;
      let cells = this.nc, count = this.orgs.length;
      const born = [];
      for (const o of this.orgs) {
        if (o.energy <= 0 || o.age > o.maxAge) { this.die(o); count--; cells -= o.body.n; continue; }
        const thr = 14 + 9 * o.body.n;
        if (o.energy >= thr && o.age > 3) {
          if (count >= C.MAX_ORG || cells + o.body.n > C.MAX_CELLS) { o.energy = thr * 0.98; continue; }
          const c = this.reproduce(o, P.mut * (o.rad > 0 ? 4 : 1));
          born.push(c); count++; cells += c.body.n;
        }
      }
      if (this.orgs.some((o) => !o.alive)) this.orgs = this.orgs.filter((o) => o.alive);
      for (const c of born) this.orgs.push(c);
    }

    die(o) {
      o.alive = false;
      this.deaths++;
      const sp = this.species.get(o.species);
      if (sp) sp.count--;
      const n = o.body.n;
      if (o.c0 >= 0 && o.c0 + n <= this.nc) {
        for (let i = 0; i < n; i++) if (rand() < 0.8) this.addNutrient(this.cx[o.c0 + i], this.cy[o.c0 + i], 2.4);
      }
      this.fx.push({ k: 'death', x: o.x, y: o.y, r: o.body.rad, h: o.genome.h });
    }

    reproduce(o, rate) {
      const m = mutate(o.genome, rate);
      const e = o.energy * 0.46;
      o.energy = e;
      const a = rand() * 6.2832;
      const probe = buildBody(m.g);
      const dist = o.body.rad + probe.rad + 1;
      let x = o.x + Math.cos(a) * dist, y = o.y + Math.sin(a) * dist;
      const d = Math.hypot(x, y), lim = C.DISH_R - probe.rad;
      if (d > lim) { x *= lim / d; y *= lim / d; }
      const c = this.makeOrg(m.g, x, y, e, o.gen + 1, o.species);
      c.ang = o.ang + gauss() * 0.5;
      if (m.structural) {
        const sp = this.species.get(o.species);
        if (!sp || shapeDist(c.body.shape, sp.shape) >= C.SPECIES_DIST) this.newSpecies(c, o.species, true);
      }
      const sp = this.species.get(c.species);
      if (sp) sp.count++;
      o.kids++; this.births++;
      if (c.gen > this.maxGen) this.maxGen = c.gen;
      for (const [key, test, text] of MILESTONES) {
        if (!this.milestones[key] && test(c.body)) {
          this.milestones[key] = this.t;
          this.log('milestone', text, { org: c.id, x: c.x, y: c.y });
        }
      }
      this.fx.push({ k: 'birth', x: c.x, y: c.y, r: c.body.rad });
      return c;
    }

    environment(dt) {
      const P = this.params;
      this.nutAcc += dt * 7 * P.soup;
      while (this.nutAcc >= 1) {
        this.nutAcc -= 1;
        const p = this.randomPoint(0.97);
        this.addNutrient(p[0], p[1], 2.5);
      }
      this.keepAcc += dt;
      if (this.keepAcc > 1) {
        this.keepAcc = 0;
        if (this.orgs.length < 12) {
          const o = this.seed(rand() < 0.7 ? T.PHOTO : T.MOUTH);
          this.fx.push({ k: 'birth', x: o.x, y: o.y, r: 8 });
        }
      }
      this.sampleAcc += dt;
      if (this.sampleAcc >= 2) { this.sampleAcc = 0; this.sample(); }
      if (this.fx.length > 400) this.fx.splice(0, this.fx.length - 400);
    }

    sample() {
      for (const sp of this.species.values()) sp.count = 0;
      for (const o of this.orgs) {
        const sp = this.species.get(o.species);
        if (sp) sp.count++;
      }
      const row = [];
      let best = null;
      for (const sp of [...this.species.values()]) {
        if (sp.count > 0) {
          if (sp.dead !== null) sp.dead = null;
          sp.peak = Math.max(sp.peak, sp.count);
          row.push([sp.id, sp.count]);
          if (!best || sp.count > best.count) best = sp;
          if (!sp.notable && sp.count >= 8) {
            sp.notable = true;
            if (this.t > 5) this.log('species', `Neue Art: ${sp.name}`, { species: sp.id });
          }
        } else if (sp.dead === null) {
          if (sp.notable) {
            sp.dead = this.t;
            this.log('extinct', `Ausgestorben: ${sp.name}`, { species: sp.id });
          } else {
            this.species.delete(sp.id);
          }
        }
      }
      // Alte ausgestorbene Arten begrenzen
      const deadOnes = [...this.species.values()].filter((s) => s.dead !== null);
      if (deadOnes.length > 200) {
        deadOnes.sort((a, b) => a.dead - b.dead);
        for (const s of deadOnes.slice(0, deadOnes.length - 200)) this.species.delete(s.id);
      }
      this.samples.push({ t: this.t, n: this.orgs.length, s: row });
      if (this.samples.length > 900) this.samples.shift();
      if (best && best.count >= 8) {
        if (!this.era || this.era.species !== best.id) {
          if (this.eraCand === best.id) this.eraCandN++;
          else { this.eraCand = best.id; this.eraCandN = 1; }
          if (this.eraCandN >= 4) {
            this.era = { species: best.id, name: best.name, since: this.t };
            this.log('era', `Ein neues Zeitalter beginnt: ${best.name} beherrscht den Tropfen`, { species: best.id });
          }
        }
      }
    }

    // ------------------------------------------------------- Speichern
    serialize() {
      const r3 = (v) => Math.round(v * 1000) / 1000;
      const r2 = (v) => Math.round(v * 100) / 100;
      const r1 = (v) => Math.round(v * 10) / 10;
      const gz = (G) => ({ g: G.g.map((x) => [x.p, x.d, x.t]), h: r3(G.h), b: G.b.map(r2), o: r3(G.o) });
      const N = this.nut, nut = [];
      for (let i = 0; i < N.n; i++) nut.push(r1(N.x[i]), r1(N.y[i]), r1(N.e[i]));
      return {
        v: 1, t: this.t, steps: this.steps, nextOrg: this.nextOrg, nextSpecies: this.nextSpecies,
        sun: this.sun, params: this.params, milestones: this.milestones, era: this.era,
        births: this.births, deaths: this.deaths, maxGen: this.maxGen,
        events: this.events.slice(-60), samples: this.samples.slice(-450),
        usedNames: [...this.usedNames], seedSpecies: this.seedSpecies,
        species: [...this.species.values()].map((s) => Object.assign({}, s, { shape: [...s.shape], genome: gz(s.genome) })),
        orgs: this.orgs.map((o) => ({
          g: gz(o.genome), x: r1(o.x), y: r1(o.y), a: r3(o.ang), e: r1(o.energy), age: r1(o.age),
          ma: r1(o.maxAge), gen: o.gen, s: o.species, k: o.kids, born: r1(o.born),
        })),
        nut,
      };
    }

    deserialize(d) {
      if (!d || d.v !== 1) return false;
      const ug = (z) => ({ g: z.g.map((x) => ({ p: x[0], d: x[1], t: x[2] })), h: z.h, b: z.b, o: z.o });
      this.t = d.t; this.steps = d.steps; this.nextOrg = d.nextOrg; this.nextSpecies = d.nextSpecies;
      this.sun = d.sun; Object.assign(this.params, d.params); this.milestones = d.milestones || {};
      this.era = d.era; this.births = d.births; this.deaths = d.deaths; this.maxGen = d.maxGen;
      this.events = d.events || []; this.samples = d.samples || [];
      this.usedNames = new Map(d.usedNames || []); this.seedSpecies = d.seedSpecies || {};
      this.species = new Map();
      for (const s of d.species) {
        this.species.set(s.id, Object.assign({}, s, { shape: new Map(s.shape), genome: ug(s.genome) }));
      }
      this.orgs = d.orgs.map((z) => {
        const o = this.makeOrg(ug(z.g), z.x, z.y, z.e, z.gen, z.s);
        o.id = this.nextOrg++;
        o.ang = z.a; o.age = z.age; o.maxAge = z.ma; o.kids = z.k; o.born = z.born;
        return o;
      });
      const N = this.nut;
      N.n = 0;
      for (let i = 0; i + 2 < d.nut.length; i += 3) this.addNutrient(d.nut[i], d.nut[i + 1], d.nut[i + 2]);
      this.impulses = []; this.fx = [];
      this.eraCand = null; this.eraCandN = 0;
      return true;
    }

    stats() {
      let cells = 0;
      for (const o of this.orgs) cells += o.body.n;
      let alive = 0;
      for (const s of this.species.values()) if (s.count > 0 && s.notable) alive++;
      return { orgs: this.orgs.length, cells, species: alive, gen: this.maxGen, nut: this.nut.n };
    }
  }

  Object.assign(U, { T, NT, TYPES, C, World, buildBody, cloneGenome, makeGenome });
})(typeof window !== 'undefined' ? window : globalThis);
