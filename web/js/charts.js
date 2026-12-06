const NS = "http://www.w3.org/2000/svg";

function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (parent) parent.appendChild(e);
  return e;
}

function niceTicks(lo, hi, n = 5) {
  if (!isFinite(lo) || !isFinite(hi)) return [];
  if (hi === lo) { hi = lo + 1; }
  const span = hi - lo;
  const step0 = Math.pow(10, Math.floor(Math.log10(span / n)));
  const err = (n * step0) / span;
  const step = step0 * (err <= 0.15 ? 10 : err <= 0.35 ? 5 : err <= 0.75 ? 2 : 1);
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(10));
  return out;
}

export function fmt(v, d = 2) {
  if (v == null || !isFinite(v)) return "–";
  const a = Math.abs(v);
  if (a >= 1000) return v.toFixed(0);
  if (a >= 100) return v.toFixed(Math.min(d, 1));
  return v.toFixed(d);
}

export function lineChart(host, { series, xLabel = "", yLabel = "", yMin, yMax, height = 240, xFmt = (v) => fmt(v, 1), yFmt = (v) => fmt(v, 2), markers = [] }) {
  host.innerHTML = "";
  const W = host.clientWidth || 520, H = height;
  const m = { l: 46, r: 12, t: 10, b: 34 };
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", height: H, class: "chart", role: "img" }, host);
  const xs = series.flatMap((s) => s.x), ys = series.flatMap((s) => [...s.y, ...(s.band ? s.y.map((v, i) => v + s.band[i]) : []), ...(s.band ? s.y.map((v, i) => v - s.band[i]) : [])]);
  let x0 = Math.min(...xs), x1 = Math.max(...xs);
  let y0 = yMin ?? Math.min(...ys), y1 = yMax ?? Math.max(...ys);
  if (y0 === y1) { y0 -= 0.5; y1 += 0.5; }
  const X = (v) => m.l + ((v - x0) / (x1 - x0 || 1)) * (W - m.l - m.r);
  const Y = (v) => H - m.b - ((v - y0) / (y1 - y0 || 1)) * (H - m.t - m.b);
  const g = el("g", { class: "axes" }, svg);
  for (const t of niceTicks(y0, y1, 4)) {
    el("line", { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: "grid" }, g);
    el("text", { x: m.l - 6, y: Y(t) + 3, "text-anchor": "end", class: "tick" }, g).textContent = yFmt(t);
  }
  for (const t of niceTicks(x0, x1, 6)) {
    el("text", { x: X(t), y: H - m.b + 14, "text-anchor": "middle", class: "tick" }, g).textContent = xFmt(t);
  }
  el("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b, class: "axis" }, g);
  if (xLabel) el("text", { x: (m.l + W - m.r) / 2, y: H - 4, "text-anchor": "middle", class: "label" }, g).textContent = xLabel;
  if (yLabel) el("text", { x: 12, y: m.t + (H - m.t - m.b) / 2, transform: `rotate(-90 12 ${m.t + (H - m.t - m.b) / 2})`, "text-anchor": "middle", class: "label" }, g).textContent = yLabel;
  for (const mk of markers) {
    el("line", { x1: X(mk.x), x2: X(mk.x), y1: m.t, y2: H - m.b, class: "marker" }, svg);
    if (mk.label) el("text", { x: X(mk.x) + 3, y: m.t + 9, class: "tick" }, svg).textContent = mk.label;
  }
  for (const s of series) {
    if (s.band) {
      const top = s.x.map((x, i) => `${X(x)},${Y(s.y[i] + s.band[i])}`);
      const bot = s.x.map((x, i) => `${X(x)},${Y(s.y[i] - s.band[i])}`).reverse();
      el("polygon", { points: [...top, ...bot].join(" "), fill: s.color, opacity: 0.13 }, svg);
    }
    el("polyline", { points: s.x.map((x, i) => `${X(x)},${Y(s.y[i])}`).join(" "), fill: "none", stroke: s.color, "stroke-width": s.width || 1.6, "stroke-dasharray": s.dash || "", "stroke-linejoin": "round" }, svg);
  }
  const legend = document.createElement("div");
  legend.className = "legend";
  for (const s of series.filter((s) => s.label)) {
    const i = document.createElement("span");
    i.innerHTML = `<i style="background:${s.color}"></i>${s.label}`;
    legend.appendChild(i);
  }
  host.appendChild(legend);
  const tip = document.createElement("div");
  tip.className = "chart-tip";
  host.appendChild(tip);
  const cursor = el("line", { y1: m.t, y2: H - m.b, class: "cursor", visibility: "hidden" }, svg);
  svg.addEventListener("mousemove", (e) => {
    const r = svg.getBoundingClientRect();
    const px = ((e.clientX - r.left) / r.width) * W;
    const xv = x0 + ((px - m.l) / (W - m.l - m.r)) * (x1 - x0);
    const s0 = series[0];
    let k = 0, bd = Infinity;
    s0.x.forEach((x, i) => { const d = Math.abs(x - xv); if (d < bd) { bd = d; k = i; } });
    cursor.setAttribute("x1", X(s0.x[k])); cursor.setAttribute("x2", X(s0.x[k]));
    cursor.setAttribute("visibility", "visible");
    tip.innerHTML = `<b>${xLabel || "x"} ${xFmt(s0.x[k])}</b>` + series.filter((s) => s.label).map((s) => `<div><i style="background:${s.color}"></i>${s.label}: ${yFmt(s.y[Math.min(k, s.y.length - 1)])}</div>`).join("");
    tip.style.display = "block";
    tip.style.left = Math.min(r.width - 220, (e.clientX - r.left) + 12) + "px";
    tip.style.top = "8px";
  });
  svg.addEventListener("mouseleave", () => { tip.style.display = "none"; cursor.setAttribute("visibility", "hidden"); });
  return svg;
}

export function barChart(host, { rows, title = "", fmtV = (v) => fmt(v, 2), height, highlight, better = "" }) {
  host.innerHTML = "";
  const W = host.clientWidth || 360;
  const rowH = 22;
  const m = { l: 170, r: 56, t: 6, b: 6 };
  const H = height || m.t + m.b + rows.length * rowH;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", height: H, class: "chart bars", role: "img" }, host);
  const vals = rows.map((r) => r.value + (r.err || 0));
  const lo = Math.min(0, ...rows.map((r) => r.value - (r.err || 0)));
  const hi = Math.max(...vals) || 1;
  const X = (v) => m.l + ((v - lo) / (hi - lo || 1)) * (W - m.l - m.r);
  rows.forEach((r, i) => {
    const y = m.t + i * rowH;
    const hl = highlight && highlight(r);
    el("text", { x: m.l - 8, y: y + rowH / 2 + 4, "text-anchor": "end", class: hl ? "tick strong" : "tick" }, svg).textContent = r.label;
    el("rect", { x: X(Math.min(0, r.value)), y: y + 4, width: Math.max(1, Math.abs(X(r.value) - X(0))), height: rowH - 8, class: hl ? "bar hl" : r.muted ? "bar muted" : "bar" }, svg);
    if (r.err) el("line", { x1: X(r.value - r.err), x2: X(r.value + r.err), y1: y + rowH / 2, y2: y + rowH / 2, class: "err" }, svg);
    el("text", { x: X(r.value + (r.err || 0)) + 5, y: y + rowH / 2 + 4, class: "tick" }, svg).textContent = fmtV(r.value);
  });
  return svg;
}

export function sparkline(host, values, { color = "currentColor", height = 34 } = {}) {
  host.innerHTML = "";
  const W = host.clientWidth || 160, H = height;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", height: H, class: "spark" }, host);
  if (values.length < 2) return svg;
  const lo = Math.min(...values), hi = Math.max(...values);
  const pts = values.map((v, i) => `${(i / (values.length - 1)) * W},${H - 2 - ((v - lo) / (hi - lo || 1)) * (H - 4)}`);
  el("polyline", { points: pts.join(" "), fill: "none", stroke: color, "stroke-width": 1.4 }, svg);
  return svg;
}
