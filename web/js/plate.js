const DPR = Math.min(window.devicePixelRatio || 1, 2);

export const palette = {
  plate: "#122029",
  road: "rgba(170, 190, 200, 0.16)",
  roadMajor: "rgba(170, 190, 200, 0.28)",
  tube: [255, 196, 30],
  water: "rgba(60, 141, 196, 0.55)",
  hospital: "#F0624D",
  demand: "#CFE0E8",
  metro: "rgba(140, 200, 230, 0.35)",
};

export function decodeU8(b64) {
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

export function decodeD(b64) {
  const q = decodeU8(b64);
  const D = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) D[i] = q[i] === 0 ? -1 : Math.pow(10, ((q[i] - 1) / 254) * 6 - 6);
  return D;
}

export class Plate {
  constructor(canvas, net, opts = {}) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.net = net;
    this.opts = Object.assign({ showMetro: false, showHazard: false, showDem: false, showRoads: true, particles: true, threshold: 0.01 }, opts);
    this.D = null;
    this.mask = null;
    this.level = null;
    this.highlight = null;
    this.overlayMask = null;
    this.hover = null;
    this.lattice = null;
    this.phase = 0;
    this.prepare();
    this.resize();
    this._ro = new ResizeObserver(() => { this.resize(); this.draw(); });
    this._ro.observe(canvas);
    canvas.addEventListener("mousemove", (e) => this.onMove(e));
    canvas.addEventListener("mouseleave", () => { this.hover = null; this.draw(); this.opts.onHover && this.opts.onHover(null); });
  }

  prepare() {
    const n = this.net;
    const P = n.meta.projection;
    this.proj = (lat, lon) => [(lon - P.lon0) * P.kx, (lat - P.lat0) * P.ky];
    let minx = Infinity, miny = Infinity, maxx = -Infinity, maxy = -Infinity;
    this.geoms = n.edges.map((e) => {
      const pts = e.geom.map(([la, lo]) => this.proj(la, lo));
      for (const [x, y] of pts) { minx = Math.min(minx, x); maxx = Math.max(maxx, x); miny = Math.min(miny, y); maxy = Math.max(maxy, y); }
      let cum = [0];
      for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
      return { pts, cum };
    });
    this.bounds = { minx, miny, maxx, maxy };
    this.major = n.edges.map((e) => /motorway|trunk|primary/.test(e.highway));
    this.terms = n.terminals.map((t) => ({ ...t, xy: this.proj(t.lat, t.lon) }));
    this.metro = (n.metro || []).map((l) => l.coords.map(([la, lo]) => this.proj(la, lo)));
  }

  resize() {
    const r = this.canvas.getBoundingClientRect();
    if (!r.width || !r.height) return;
    this.w = r.width; this.h = r.height;
    this.canvas.width = Math.round(r.width * DPR);
    this.canvas.height = Math.round(r.height * DPR);
    const b = this.bounds, pad = 18;
    const s = Math.min((this.w - 2 * pad) / (b.maxx - b.minx), (this.h - 2 * pad) / (b.maxy - b.miny));
    this.s = s;
    this.ox = (this.w - s * (b.maxx - b.minx)) / 2 - s * b.minx;
    this.oy = (this.h + s * (b.maxy - b.miny)) / 2 + s * b.miny;
    this.base = null;
  }

  sx(x) { return this.ox + this.s * x; }
  sy(y) { return this.oy - this.s * y; }

  path(ctx, i) {
    const p = this.geoms[i].pts;
    ctx.moveTo(this.sx(p[0][0]), this.sy(p[0][1]));
    for (let k = 1; k < p.length; k++) ctx.lineTo(this.sx(p[k][0]), this.sy(p[k][1]));
  }

  buildBase() {
    const c = document.createElement("canvas");
    c.width = this.canvas.width; c.height = this.canvas.height;
    const ctx = c.getContext("2d");
    ctx.scale(DPR, DPR);
    ctx.fillStyle = palette.plate;
    ctx.fillRect(0, 0, this.w, this.h);
    if (this.opts.showDem && this.net.dem) this.drawDem(ctx);
    if (this.opts.showRoads) {
      ctx.lineCap = "round";
      for (const major of [false, true]) {
        ctx.beginPath();
        ctx.strokeStyle = major ? palette.roadMajor : palette.road;
        ctx.lineWidth = major ? 1.1 : 0.7;
        for (let i = 0; i < this.geoms.length; i++) if (this.major[i] === major) this.path(ctx, i);
        ctx.stroke();
      }
    }
    if (this.opts.showHazard) {
      for (let i = 0; i < this.geoms.length; i++) {
        const h = this.net.edges[i].hazard;
        if (h <= 0.02) continue;
        ctx.beginPath();
        ctx.strokeStyle = `rgba(80, 160, 220, ${0.15 + 0.75 * h})`;
        ctx.lineWidth = 0.8 + 1.6 * h;
        this.path(ctx, i);
        ctx.stroke();
      }
    }
    if (this.opts.showMetro) {
      ctx.strokeStyle = palette.metro;
      ctx.lineWidth = 1.4;
      ctx.setLineDash([3, 3]);
      for (const l of this.metro) {
        ctx.beginPath();
        l.forEach(([x, y], k) => (k ? ctx.lineTo(this.sx(x), this.sy(y)) : ctx.moveTo(this.sx(x), this.sy(y))));
        ctx.stroke();
      }
      ctx.setLineDash([]);
    }
    this.base = c;
    this.baseKey = this.baseSignature();
  }

  drawDem(ctx) {
    const d = this.net.dem;
    const ny = d.lats.length, nx = d.lons.length;
    let zmin = Infinity, zmax = -Infinity;
    for (const row of d.z) for (const v of row) { zmin = Math.min(zmin, v); zmax = Math.max(zmax, Math.min(v, 120)); }
    const dlat = (d.lats[1] - d.lats[0]) / 2, dlon = (d.lons[1] - d.lons[0]) / 2;
    for (let i = 0; i < ny; i++) for (let j = 0; j < nx; j++) {
      const z = Math.min(d.z[i][j], 120);
      const t = (z - zmin) / (zmax - zmin || 1);
      const [x0, y0] = this.proj(d.lats[i] - dlat, d.lons[j] - dlon);
      const [x1, y1] = this.proj(d.lats[i] + dlat, d.lons[j] + dlon);
      const l = 10 + 26 * Math.sqrt(t);
      ctx.fillStyle = `hsl(${200 - 160 * t}, ${18 + 20 * t}%, ${l}%)`;
      ctx.fillRect(this.sx(x0), this.sy(y1), this.sx(x1) - this.sx(x0) + 0.6, this.sy(y0) - this.sy(y1) + 0.6);
    }
  }

  baseSignature() { return [this.w, this.h, this.opts.showDem, this.opts.showHazard, this.opts.showMetro, this.opts.showRoads].join("|"); }

  setOptions(o) { Object.assign(this.opts, o); this.base = null; this.draw(); }
  setD(D) { this.D = D; this.draw(); }
  setMask(mask) { this.mask = mask; this.draw(); }
  setLevel(level) { this.level = level; this.draw(); }
  setOverlay(mask, color) { this.overlayMask = mask; this.overlayColor = color; this.draw(); }
  setLattice(lat) { this.lattice = lat; this.draw(); }

  draw() {
    if (!this.w) return;
    const ctx = this.ctx;
    if (!this.base || this.baseKey !== this.baseSignature()) this.buildBase();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.drawImage(this.base, 0, 0);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    if (this.lattice) { this.drawLattice(ctx); this.drawTerminals(ctx); return; }
    if (this.level != null) {
      ctx.beginPath();
      ctx.strokeStyle = palette.water;
      ctx.lineWidth = 3.2;
      ctx.lineCap = "round";
      for (let i = 0; i < this.geoms.length; i++) if (this.net.edges[i].onset < this.level) this.path(ctx, i);
      ctx.stroke();
    }
    if (this.overlayMask) {
      ctx.beginPath();
      ctx.strokeStyle = this.overlayColor || "rgba(255,255,255,0.7)";
      ctx.lineWidth = 2;
      for (const i of this.overlayMask) this.path(ctx, i);
      ctx.stroke();
    }
    if (this.D) this.drawTubes(ctx);
    else if (this.mask) this.drawMask(ctx);
    this.drawTerminals(ctx);
  }

  drawTubes(ctx) {
    const D = this.D;
    const [r, g, b] = palette.tube;
    ctx.lineCap = "round";
    const thr = this.opts.threshold;
    const order = [];
    for (let i = 0; i < D.length; i++) if (D[i] > thr * 0.1) order.push(i);
    order.sort((a, c) => D[a] - D[c]);
    for (const i of order) {
      const d = D[i];
      const on = d > thr;
      const t = Math.min(1, Math.sqrt(d));
      ctx.beginPath();
      ctx.strokeStyle = on ? `rgba(${r},${g},${b},${0.35 + 0.65 * t})` : `rgba(${r},${g},${b},0.12)`;
      ctx.lineWidth = on ? 0.8 + 4.2 * t : 0.6;
      this.path(ctx, i);
      ctx.stroke();
    }
    if (this.opts.particles) this.drawParticles(ctx, order.filter((i) => D[i] > thr));
  }

  drawParticles(ctx, edges) {
    ctx.fillStyle = "rgba(255, 244, 200, 0.85)";
    const ph = this.phase;
    for (const i of edges) {
      const g = this.geoms[i];
      const L = g.cum[g.cum.length - 1];
      const n = Math.max(1, Math.min(6, Math.round(L / 900)));
      for (let k = 0; k < n; k++) {
        const base = (k + 0.5) / n;
        const s = base + 0.35 / n * Math.sin(ph + i * 0.7 + k);
        const pos = this.along(g, Math.max(0, Math.min(1, s)) * L);
        ctx.beginPath();
        ctx.arc(this.sx(pos[0]), this.sy(pos[1]), 1.15 + 1.4 * Math.min(1, Math.sqrt(this.D[i])), 0, 6.283);
        ctx.fill();
      }
    }
  }

  along(g, d) {
    const c = g.cum;
    let k = 1;
    while (k < c.length - 1 && c[k] < d) k++;
    const seg = c[k] - c[k - 1] || 1;
    const t = Math.max(0, Math.min(1, (d - c[k - 1]) / seg));
    const a = g.pts[k - 1], b = g.pts[k];
    return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])];
  }

  drawMask(ctx) {
    const [r, g, b] = palette.tube;
    ctx.beginPath();
    ctx.strokeStyle = `rgba(${r},${g},${b},0.95)`;
    ctx.lineWidth = 2.6;
    ctx.lineCap = "round";
    for (const i of this.mask) this.path(ctx, i);
    ctx.stroke();
  }

  drawLattice(ctx) {
    const L = this.lattice;
    const [W, H] = L.shape;
    if (!L.image || L.imageKey !== L.key) {
      const c = document.createElement("canvas");
      c.width = W; c.height = H;
      const cx = c.getContext("2d");
      const img = cx.createImageData(W, H);
      const ph = L.data;
      for (let x = 0; x < W; x++) for (let y = 0; y < H; y++) {
        const v = ph[x * H + y] / 255;
        const o = ((H - 1 - y) * W + x) * 4;
        if (v <= 0) { img.data[o + 3] = 0; continue; }
        const t = Math.min(1, v);
        img.data[o] = 255; img.data[o + 1] = Math.round(235 - 190 * t); img.data[o + 2] = Math.round(120 - 110 * t);
        img.data[o + 3] = Math.round(90 + 165 * t);
      }
      cx.putImageData(img, 0, 0);
      L.image = c; L.imageKey = L.key;
    }
    const b = this.bounds;
    const t = this.terms;
    let lonmin = Infinity, latmin = Infinity;
    for (const k of t) { lonmin = Math.min(lonmin, k.lon); latmin = Math.min(latmin, k.lat); }
    const m = L.margin || 10;
    const [x0, y0] = this.proj(latmin - m / 1000, lonmin - m / 1000);
    const [x1, y1] = this.proj(latmin + (H - m) / 1000, lonmin + (W - m) / 1000);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(L.image, this.sx(x0), this.sy(y1), this.sx(x1) - this.sx(x0), this.sy(y0) - this.sy(y1));
    if (L.foodEdges) {
      ctx.strokeStyle = "rgba(255,255,255,0.55)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (const [a, c] of L.foodEdges) {
        const A = t[a], C = t[c];
        if (!A || !C) continue;
        ctx.moveTo(this.sx(A.xy[0]), this.sy(A.xy[1]));
        ctx.lineTo(this.sx(C.xy[0]), this.sy(C.xy[1]));
      }
      ctx.stroke();
    }
  }

  drawTerminals(ctx) {
    for (const t of this.terms) {
      const x = this.sx(t.xy[0]), y = this.sy(t.xy[1]);
      ctx.beginPath();
      if (t.kind === "hospital") {
        ctx.fillStyle = palette.hospital;
        const r = 3.4;
        ctx.rect(x - r, y - r, 2 * r, 2 * r);
        ctx.fill();
        ctx.fillStyle = "#fff";
        ctx.fillRect(x - 0.7, y - 2.2, 1.4, 4.4);
        ctx.fillRect(x - 2.2, y - 0.7, 4.4, 1.4);
      } else {
        ctx.fillStyle = palette.demand;
        ctx.arc(x, y, 1.6 + 0.9 * Math.min(3, t.weight), 0, 6.283);
        ctx.fill();
        ctx.strokeStyle = palette.plate;
        ctx.lineWidth = 0.8;
        ctx.stroke();
      }
    }
    if (this.hover) {
      const t = this.hover;
      const x = this.sx(t.xy[0]), y = this.sy(t.xy[1]);
      ctx.beginPath();
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 1.4;
      ctx.arc(x, y, 7, 0, 6.283);
      ctx.stroke();
    }
  }

  onMove(e) {
    const r = this.canvas.getBoundingClientRect();
    const mx = e.clientX - r.left, my = e.clientY - r.top;
    let best = null, bd = 10;
    for (const t of this.terms) {
      const d = Math.hypot(this.sx(t.xy[0]) - mx, this.sy(t.xy[1]) - my);
      if (d < bd) { bd = d; best = t; }
    }
    if (best !== this.hover) {
      this.hover = best;
      this.draw();
      this.opts.onHover && this.opts.onHover(best, e);
    }
  }

  animate(on) {
    if (on && !this._raf) {
      const loop = () => { this.phase += 0.06; this.draw(); this._raf = requestAnimationFrame(loop); };
      this._raf = requestAnimationFrame(loop);
    } else if (!on && this._raf) {
      cancelAnimationFrame(this._raf);
      this._raf = null;
    }
  }

  destroy() { this.animate(false); this._ro.disconnect(); }
}
