import { Plate, decodeD, decodeU8 } from "./plate.js";
import { lineChart, barChart, sparkline, fmt } from "./charts.js";
import { methodology } from "./method.js";

const $ = (s, r = document) => r.querySelector(s);
const view = $("#view");
const tooltip = $("#tooltip");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

const S = { city: null, cities: [], net: null, summary: null, status: null, results: {}, overview: null };

const CITY_FREE = /^\/api\/(cities|overview|sim\/)/;
function cq(path) {
  if (!S.city || !path.startsWith("/api/") || CITY_FREE.test(path) || /[?&]city=/.test(path)) return path;
  return path + (path.includes("?") ? "&" : "?") + "city=" + encodeURIComponent(S.city);
}

function cityName() {
  return (S.net && S.net.meta.city_name) || (S.cities.find((c) => c.id === S.city) || {}).name || "the city";
}

async function api(path, opts = {}) {
  if (opts.body && (path === "/api/sim" || path === "/api/experiments")) opts = { ...opts, body: { city: S.city, ...opts.body } };
  const r = await fetch(cq(path), {
    headers: { "Content-Type": "application/json" },
    ...opts,
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });
  if (!r.ok) {
    let msg = r.statusText;
    try { msg = (await r.json()).detail || msg; } catch (e) {}
    throw new Error(msg);
  }
  return r.json();
}

const LABEL = {
  harp: "HARP (proposed)", tero: "Tero 2010 solver", original: "Original SlimeMould",
  steiner: "Steiner tree", steiner_hazard: "Hazard-weighted Steiner", steiner_aug: "Steiner + augmentation",
  sp_union: "All-pairs Dijkstra union", access_spt: "Nearest-hospital Dijkstra", mst: "Terminal MST",
  steiner_resolve: "Steiner re-solved per stage", harp_k8: "HARP, k = 8",
};
const COLOR = {
  harp: "#D99A00", tero: "#4B5B63", original: "#9A7FB8", steiner: "#2F79AE", steiner_hazard: "#5BA3C9",
  steiner_aug: "#1F4E6E", sp_union: "#C9452F", access_spt: "#E58B7A", mst: "#8FA3AC", steiner_resolve: "#2F79AE",
  harp_full: "#D99A00", harp_k8: "#8C6200", no_hazard: "#A3CFA0", no_demand: "#7FB2D6", no_multisource: "#C79BD1", no_boost: "#E3A58F", cold_restart: "#999",
};

function showTip(html, e) {
  if (!html) { tooltip.style.display = "none"; return; }
  tooltip.innerHTML = html;
  tooltip.style.display = "block";
  tooltip.style.left = Math.min(innerWidth - 300, e.clientX + 14) + "px";
  tooltip.style.top = e.clientY + 14 + "px";
}

function termTip(t, e) {
  if (!t) return showTip(null);
  const body = t.kind === "hospital"
    ? `<b>${t.name}</b>${t.name_local ? `<br>${t.name_local}` : ""}<br>Hospital · capacity weight ${fmt(t.weight, 2)}${t.beds ? ` (${t.beds} beds)` : ""}<br>OSM ${t.osm}`
    : `<b>${t.name || "Metro station"}</b><br>Metro station · ${(t.lines || []).join(", ") || "line unknown"}<br>Demand weight ${t.weight}`;
  showTip(body + `<br><span style="opacity:.7">snapped ${t.snap_m} m to road graph</span>`, e);
}

class Service {
  constructor(net) {
    this.net = net;
    this.u = Int32Array.from(net.edges.map((e) => e.u));
    this.v = Int32Array.from(net.edges.map((e) => e.v));
    this.onset = Float64Array.from(net.edges.map((e) => e.onset));
    this.demand = net.terminals.filter((t) => t.kind === "demand");
    this.hosp = net.terminals.filter((t) => t.kind === "hospital");
  }
  reach(edgeIdx, level) {
    const p = new Int32Array(this.net.nodes.length).map((_, i) => i);
    const f = (x) => { while (p[x] !== x) { p[x] = p[p[x]]; x = p[x]; } return x; };
    for (const i of edgeIdx) {
      if (level != null && this.onset[i] < level) continue;
      const a = f(this.u[i]), b = f(this.v[i]);
      if (a !== b) p[a] = b;
    }
    const hs = new Set(this.hosp.map((h) => f(h.node)));
    return this.demand.map((d) => hs.has(f(d.node)));
  }
  at(mask, level) {
    if (!this.all) this.all = Array.from({ length: this.u.length }, (_, i) => i);
    const ref = this.reach(this.all, level);
    const got = this.reach(mask, level);
    let a = 0, b = 0;
    this.demand.forEach((d, i) => { if (ref[i]) { b += d.weight; if (got[i]) a += d.weight; } });
    return b ? a / b : 0;
  }
}

async function ensureBase() {
  if (!S.net) S.net = await api("/api/network");
  if (!S.service) S.service = new Service(S.net);
  if (!S.summary) { try { S.summary = await api("/api/summary"); } catch (e) { S.summary = null; } }
}

async function result(method) {
  if (!S.results[method]) S.results[method] = await api(`/api/result/${method}`);
  return S.results[method];
}

function levelRange() {
  const on = S.net.edges.map((e) => e.onset).sort((a, b) => a - b);
  return [on[0], on[Math.floor(on.length * 0.6)]];
}

function slider(id, label, min, max, step, value, unit = "") {
  return `<div class="field"><label for="${id}">${label}<output id="${id}-o">${value}${unit}</output></label>
    <input class="range" type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${value}"></div>`;
}

function bindOut(root, id, unit = "", f = (v) => v) {
  const i = $("#" + id, root), o = $("#" + id + "-o", root);
  const up = () => (o.textContent = f(+i.value) + unit);
  i.addEventListener("input", up);
  up();
  return i;
}

const views = {};
let cleanup = null;

views.overview = async (root) => {
  root.innerHTML = `
  <header class="view-head">
    <h1>Hospital access networks that stay connected as the water rises</h1>
    <p class="lede" id="hero-lede"></p>
  </header>
  <section class="hero">
    <div class="plate-wrap" id="hero-plate"><canvas aria-label="Map of the selected city with the selected network"></canvas>
      <div class="plate-legend"><span><i style="background:#FFC41E"></i>network</span><span><i style="background:#3C8DC4"></i>flooded road</span><span><i class="sq" style="background:#F0624D"></i>hospital</span><span><i class="dot" style="background:#CFE0E8"></i>metro station</span></div>
      <div class="plate-badge" id="hero-badge"></div>
    </div>
    <div class="hero-side">
      <div class="seg" role="group" aria-label="Network shown" id="hero-seg">
        <button data-m="harp" aria-pressed="true">HARP</button><button data-m="tero" aria-pressed="false">Tero 2010</button><button data-m="steiner" aria-pressed="false">Steiner</button><button data-m="original" aria-pressed="false">Original</button>
      </div>
      <div id="hero-level"></div>
      <div class="readout">
        <div class="muted small">Demand that can still reach a hospital through the <span id="hero-name">HARP</span> network</div>
        <div class="big num" id="hero-big">–</div>
        <div class="cmp" id="hero-cmp"></div>
      </div>
      <p class="small muted">Percentages are relative to what the full road network could still serve at this water level, so a design scores 100% if it loses no one the city's roads could have saved.</p>
    </div>
  </section>
  <section class="event" id="event"></section>
  <section class="findings" id="findings"></section>
  <h2>Across India's metro cities</h2>
  <p class="small muted" style="max-width:80ch">The same models, parameters and metrics on five cities. Click a row to switch city. Each cell is the mean over seeds from the stored experiment runs.</p>
  <div id="cities-table"></div>
  <h2>System status</h2>
  <div id="status-table"></div>`;
  await ensureBase();
  const [lo, hi] = levelRange();
  $("#hero-level", root).innerHTML = slider("lvl", "Water level above mean sea level", lo.toFixed(1), hi.toFixed(1), 0.1, lo.toFixed(1), " m");
  const lvl = bindOut(root, "lvl", " m", (v) => v.toFixed(1));
  const plate = new Plate($("#hero-plate canvas", root), S.net, { particles: false, onHover: termTip });
  const methods = ["harp", "tero", "steiner", "original"];
  let current = "harp";
  const masks = {};
  const M = S.net.meta;
  $("#hero-lede", root).textContent = `A Physarum polycephalum transport model grows a road backbone linking ${M.n_demand} ${M.metro_system} stations to ${M.n_hospital} major hospitals across ${M.city_name}, steers its tubes away from low-lying roads and re-grows around flooded ones. Drag the water level to see which designs keep people connected to care.`;
  $("#event", root).innerHTML = `<div class="event-card"><div class="k">Why ${M.city_name}</div><p>${M.event}</p><p class="small muted">Flood source in this model: ${M.water}. Water levels are metres above mean sea level on the SRTM terrain model; ${M.event_level ? `for comparison, the ${M.event_level.toFixed(2)} m gauge record is on the same datum, but a 90 m terrain model is far too coarse to place it exactly.` : "rain-driven floods are approximated by filling the lowest, hydraulically connected ground first."}</p></div>`;
  const update = () => {
    const L = +lvl.value;
    plate.mask = masks[current] || [];
    plate.setLevel(L);
    $("#hero-name", root).textContent = LABEL[current];
    const v = masks[current] ? S.service.at(masks[current], L) : NaN;
    $("#hero-big", root).textContent = isFinite(v) ? (100 * v).toFixed(1) + "%" : masks[current] === null ? "unavailable" : "growing…";
    $("#hero-cmp", root).innerHTML = methods.filter((m) => m !== current && masks[m]).map((m) => `<span>${LABEL[m]}</span><span>${(100 * S.service.at(masks[m], L)).toFixed(1)}%</span>`).join("");
    const km = masks[current] ? masks[current].reduce((a, i) => a + S.net.edges[i].length, 0) / 1000 : 0;
    $("#hero-badge", root).innerHTML = `<b>${km.toFixed(0)} km</b>of road in network`;
  };
  $("#hero-seg", root).addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    current = b.dataset.m;
    root.querySelectorAll("#hero-seg button").forEach((x) => x.setAttribute("aria-pressed", x === b));
    update();
  });
  lvl.addEventListener("input", update);
  update();
  let alive = true;
  methods.forEach((m) => result(m).then((r) => { masks[m] = r.mask; if (alive) update(); }).catch(() => { masks[m] = null; if (alive) update(); }));
  renderFindings($("#findings", root));
  renderCities($("#cities-table", root));
  const st = S.status || (S.status = await api("/api/status"));
  const m = st.meta;
  $("#status-table", root).innerHTML = `<div class="table-scroll"><table>
    <tr><th>Component</th><th>State</th></tr>
    <tr><td>Road graph (OSM motorway–secondary, degree-2 nodes contracted)</td><td>${m.n_nodes} junctions, ${m.n_edges} road links, ${m.total_road_km} km</td></tr>
    <tr><td>Demand hubs (${m.metro_system} stations, OSM)</td><td>${m.n_demand} of ${m.raw_counts.station_nodes} station nodes after merging within 250 m</td></tr>
    <tr><td>Major hospitals (OSM campuses, ≥ 50 beds or emergency, merged within 800 m)</td><td>${m.n_hospital} of ${m.raw_counts.hospital_tags} amenity=hospital records</td></tr>
    <tr><td>Elevation (${m.sources.elevation})</td><td>${S.net.dem.lats.length} × ${S.net.dem.lons.length} grid</td></tr>
    <tr><td>Stored experiment runs</td><td>${st.runs}</td></tr>
    <tr><td>Live simulation sessions</td><td>${st.sessions}</td></tr>
  </table></div>`;
  return () => { alive = false; plate.destroy(); };
};

function renderFindings(host) {
  const s = S.summary;
  if (!s || !s.main || !s.main.harp) {
    host.innerHTML = `<div class="notice">No experiment summary yet. Run <code>python -m physaroute.pipeline experiments</code> to produce the results this page reports.</div>`;
    return;
  }
  const g = (m, k) => s.main[m] && s.main[m][k] ? s.main[m][k].mean : NaN;
  const pct = (v) => (100 * v).toFixed(1) + "%";
  const d = s.dynamic || {};
  const items = [
    { v: pct(g("harp", "resilience_index")), t: `Mean demand kept connected across 24 flood levels by HARP, against ${pct(g("tero", "resilience_index"))} for the Tero 2010 solver and ${pct(g("steiner", "resilience_index"))} for a Steiner tree.` },
    { v: `${fmt(g("harp", "TL_km"), 0)} km`, t: `HARP network length, against ${fmt(g("steiner", "TL_km"), 0)} km for the Steiner tree and ${fmt(g("sp_union", "TL_km"), 0)} km for the union of all shortest paths.` },
    { v: pct(g("harp", "FT_length")), t: `Share of HARP network length whose loss does not cut off any terminal (Tero 2010: ${pct(g("tero", "FT_length"))}; Steiner tree: ${pct(g("steiner", "FT_length"))}).` },
  ];
  if (d.harp_full && d.tero) items.push({ v: pct(d.harp_full.service_auc.mean), t: `Average service during a five-stage rising flood with online re-adaptation; Tero 2010 reaches ${pct(d.tero.service_auc.mean)}.` });
  host.innerHTML = items.map((i) => `<div class="finding"><div class="v num">${i.v}</div><p>${i.t}</p></div>`).join("");
}

async function renderCities(host) {
  if (!S.overview) S.overview = await api("/api/overview").catch(() => null);
  const o = S.overview;
  if (!o || !o.main || !Object.keys(o.main).length) { host.innerHTML = `<div class="notice">No cross-city results yet. Run <code>python -m physaroute.pipeline experiments</code>.</div>`; return; }
  const ms = ["harp", "tero", "steiner", "steiner_hazard", "original"];
  const v = (c, m, k) => (o.main[c][m] || {})[k];
  const pct = (x) => (x == null ? "–" : (100 * x).toFixed(1) + "%");
  host.innerHTML = `<div class="table-scroll"><table class="city-table"><tr><th rowspan="2">City</th><th colspan="${ms.length}">Flood resilience (demand kept connected)</th><th colspan="3">Network length, km</th></tr>
    <tr>${ms.map((m) => `<th>${LABEL[m]}</th>`).join("")}<th>HARP</th><th>Tero</th><th>Steiner</th></tr>
    ${Object.keys(o.main).map((c) => `<tr class="${c === S.city ? "hl" : ""} clickable" data-city="${c}"><td>${o.cities[c].name}</td>${ms.map((m) => `<td>${pct(v(c, m, "resilience_index"))}</td>`).join("")}<td>${fmt(v(c, "harp", "TL_km"), 0)}</td><td>${fmt(v(c, "tero", "TL_km"), 0)}</td><td>${fmt(v(c, "steiner", "TL_km"), 0)}</td></tr>`).join("")}
  </table></div>`;
  host.querySelectorAll("tr[data-city]").forEach((tr) => tr.addEventListener("click", () => setCity(tr.dataset.city)));
}

const PARAMS = [
  ["mu", "Flux feedback exponent μ", 1, 2.6, 0.05],
  ["I0", "Total flux I₀", 0.25, 6, 0.25],
  ["dt", "Time step Δt", 0.01, 0.5, 0.01],
  ["alpha_hazard", "Flood-hazard aversion α", 0, 10, 0.5],
  ["k_sources", "Flow patterns per step k", 1, 12, 1],
  ["gravity_km", "Hospital choice distance scale (km)", 1, 20, 0.5],
  ["boost", "Conductance kick near damage", 0, 0.05, 0.001],
];
const DEFAULTS = {
  tero: { mu: 1.8, I0: 2, dt: 0.05, alpha_hazard: 0, k_sources: 1, gravity_km: 6, boost: 0.005 },
  harp: { mu: 1.8, I0: 2, dt: 0.05, alpha_hazard: 3, k_sources: 4, gravity_km: 6, boost: 0.005 },
};

class SimController {
  constructor({ plate, onState, model = "harp", seed = 0, params = {} }) {
    this.plate = plate; this.onState = onState; this.model = model; this.seed = seed; this.params = params;
    this.playing = false; this.id = null; this.busy = false; this.stepN = 25;
  }
  async create() {
    this.stop();
    if (this.id) api(`/api/sim/${this.id}`, { method: "DELETE" }).catch(() => {});
    const st = await api("/api/sim", { method: "POST", body: { model: this.model, seed: this.seed, params: this.params } });
    this.id = st.id;
    this.apply(st);
  }
  apply(st) {
    if (this.dead) return;
    this.state = st;
    if (st.model === "original") {
      this.plate.setLattice({ shape: st.shape, data: decodeU8(st.pheromone), key: st.steps + ":" + Math.random(), foodEdges: st.food_edges, margin: 10 });
    } else {
      this.plate.lattice = null;
      this.plate.D = decodeD(st.D);
      this.plate.draw();
    }
    this.onState && this.onState(st);
  }
  async step(n = this.stepN) {
    if (!this.id || this.busy) return;
    this.busy = true;
    try { this.apply(await api(`/api/sim/${this.id}/step`, { method: "POST", body: { n } })); }
    finally { this.busy = false; }
  }
  async flood(level) {
    if (!this.id) return;
    this.apply(await api(`/api/sim/${this.id}/flood`, { method: "POST", body: { level } }));
    this.plate.setLevel(level);
  }
  play() {
    if (this.playing) return;
    this.playing = true;
    const loop = async () => {
      if (!this.playing) return;
      try { await this.step(); } catch (e) { this.playing = false; if (!this.dead) this.onError && this.onError(e); return; }
      if (this.state && this.state.done) { this.playing = false; this.onState && this.onState(this.state); return; }
      setTimeout(loop, 30);
    };
    loop();
  }
  stop() { this.playing = false; }
  destroy() { this.dead = true; this.stop(); if (this.id) api(`/api/sim/${this.id}`, { method: "DELETE" }).catch(() => {}); }
}

views.simulation = async (root) => {
  root.innerHTML = `
  <header class="view-head"><h1>Live simulation</h1>
  <p class="lede">Each iteration solves Kirchhoff's flow equations over the real <span class="city-name"></span> road graph, thickens tubes that carry flux and lets idle ones decay. Bright beads show shuttle streaming along tubes that survive the threshold.</p></header>
  <section class="workbench">
    <div>
      <div class="plate-wrap plate-tall" id="sim-plate"><canvas aria-label="Simulation plate"></canvas>
        <div class="plate-legend"><span><i style="background:#FFC41E"></i>tube, width ∝ √conductance</span><span><i style="background:#3C8DC4"></i>flooded road</span><span><i class="sq" style="background:#F0624D"></i>hospital</span><span><i class="dot" style="background:#CFE0E8"></i>metro station</span></div>
        <div class="plate-badge" id="sim-badge"></div>
      </div>
      <div class="grid2" style="margin-top:18px">
        <div class="figure chart-host"><h3>Network length above threshold</h3><div id="ch-tl"></div></div>
        <div class="figure chart-host"><h3>Relative conductance change per step</h3><div id="ch-ch"></div></div>
      </div>
    </div>
    <aside>
      <div class="panel">
        <div class="seg" role="group" aria-label="Model" id="sim-model">
          <button data-m="harp" aria-pressed="true">HARP</button><button data-m="tero" aria-pressed="false">Tero 2010</button><button data-m="original" aria-pressed="false">Original lattice</button>
        </div>
        <div class="field"><label for="seed">Random seed</label><input type="number" id="seed" value="0" min="0" max="9999"></div>
        <div id="params"></div>
        <div class="btn-row">
          <button class="btn" id="b-new">Start new run</button>
          <button class="btn go" id="b-play">Play</button>
          <button class="btn ghost" id="b-step">Step</button>
        </div>
        <div class="field"><label for="stepn">Iterations per step</label><select id="stepn"><option>1</option><option>5</option><option>10</option><option selected>25</option><option>50</option></select></div>
      </div>
      <div class="panel" id="flood-panel">
        <h3>Flood the city</h3>
        <div id="flood-slider"></div>
        <button class="btn water" id="b-flood">Close roads below this level</button>
        <p class="small muted" style="margin-top:10px">Closing is permanent for this run, as in a rising flood. Watch how the network re-routes.</p>
      </div>
      <div class="panel"><h3>Current state</h3><div class="stats" id="sim-stats"></div><div id="sim-err"></div></div>
    </aside>
  </section>`;
  await ensureBase();
  const plate = new Plate($("#sim-plate canvas", root), S.net, { onHover: termTip });
  if (!reduceMotion) plate.animate(true);
  let model = "harp";
  const renderParams = () => {
    const host = $("#params", root);
    if (model === "original") {
      host.innerHTML = slider("p-decay", "Pheromone decay (original code)", 0.1, 0.3, 0.01, 0.2) + `<p class="small muted">Runs the unmodified MoeBuTa/SlimeMould cellular automaton on a 1/1000-degree lattice. Lines join foods in the order the mould reached them.</p>`;
      bindOut(root, "p-decay");
      $("#flood-panel", root).style.display = "none";
      return;
    }
    $("#flood-panel", root).style.display = "";
    host.innerHTML = PARAMS.map(([k, l, a, b, s]) => slider("p-" + k, l, a, b, s, DEFAULTS[model][k])).join("");
    PARAMS.forEach(([k]) => bindOut(root, "p-" + k));
  };
  const readParams = () => {
    if (model === "original") return { decay: +$("#p-decay", root).value };
    const o = {};
    PARAMS.forEach(([k]) => (o[k] = +$("#p-" + k, root).value));
    o.k_sources = Math.round(o.k_sources);
    return o;
  };
  const [lo, hi] = levelRange();
  $("#flood-slider", root).innerHTML = slider("flv", "Water level", lo.toFixed(1), hi.toFixed(1), 0.1, (lo + (hi - lo) * 0.35).toFixed(1), " m");
  const flv = bindOut(root, "flv", " m", (v) => v.toFixed(1));
  flv.addEventListener("input", () => plate.setLevel(+flv.value));
  const tlS = [], chS = [], tS = [];
  const ctl = new SimController({ plate, model });
  ctl.onError = (e) => { const el = $("#sim-err", root); if (el) el.innerHTML = `<div class="notice error">${e.message}</div>`; };
  ctl.onState = (st) => {
    const stats = $("#sim-stats", root);
    $("#b-play", root).textContent = ctl.playing ? "Pause" : "Play";
    if (st.model === "original") {
      stats.innerHTML = `<div class="stat"><div class="v">${st.steps}</div><div class="k">CA steps</div></div>
        <div class="stat"><div class="v">${st.reached}/${st.n_foods}</div><div class="k">foods reached</div></div>
        <div class="stat"><div class="v">${st.agents.at(-1) ?? 0}</div><div class="k">slime cells</div></div>
        <div class="stat"><div class="v">${fmt(st.elapsed_s, 1)} s</div><div class="k">compute time</div></div>`;
      $("#sim-badge", root).innerHTML = `<b>${st.reached}/${st.n_foods}</b>foods connected`;
      if (st.error) $("#sim-err", root).innerHTML = `<div class="notice error">The original code stopped: ${st.error}</div>`;
      if (st.reached_series.length > 1) {
        const x = st.reached_series.map((_, i) => st.steps - st.reached_series.length + i + 1);
        lineChart($("#ch-tl", root), { series: [{ x, y: st.reached_series, color: COLOR.original, label: "foods reached" }], xLabel: "step", height: 180, yFmt: (v) => fmt(v, 0) });
        lineChart($("#ch-ch", root), { series: [{ x, y: st.agents.slice(-x.length), color: COLOR.original, label: "slime cells" }], xLabel: "step", height: 180, yFmt: (v) => fmt(v, 0) });
      }
      return;
    }
    stats.innerHTML = `<div class="stat"><div class="v">${st.t}</div><div class="k">iterations</div></div>
      <div class="stat"><div class="v">${fmt(st.TL_km, 1)}</div><div class="k">km of tubes</div></div>
      <div class="stat"><div class="v">${(100 * st.served).toFixed(1)}%</div><div class="k">demand reaching a hospital</div></div>
      <div class="stat"><div class="v">${st.failed}</div><div class="k">flooded road links</div></div>`;
    $("#sim-badge", root).innerHTML = `<b>${(100 * st.served).toFixed(1)}%</b>demand served`;
    const h = st.history;
    if (h.length > 1) {
      lineChart($("#ch-tl", root), { series: [{ x: h.map((r) => r.t), y: h.map((r) => r.TL_km), color: COLOR[st.model], label: "network km" }], xLabel: "iteration", height: 180, yFmt: (v) => fmt(v, 0) });
      lineChart($("#ch-ch", root), { series: [{ x: h.map((r) => r.t), y: h.map((r) => Math.log10(Math.max(r.change, 1e-8))), color: COLOR[st.model], label: "log₁₀ change" }], xLabel: "iteration", height: 180 });
    }
  };
  const restart = async () => {
    $("#sim-err", root).innerHTML = "";
    ctl.model = model; ctl.seed = +$("#seed", root).value; ctl.params = readParams();
    ctl.stepN = model === "original" ? Math.min(5, +$("#stepn", root).value) : +$("#stepn", root).value;
    plate.setLevel(null);
    $("#b-new", root).disabled = true;
    try { await ctl.create(); } catch (e) { ctl.onError(e); }
    $("#b-new", root).disabled = false;
  };
  $("#sim-model", root).addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    model = b.dataset.m;
    root.querySelectorAll("#sim-model button").forEach((x) => x.setAttribute("aria-pressed", x === b));
    renderParams();
    restart();
  });
  $("#b-new", root).onclick = restart;
  $("#b-play", root).onclick = () => { ctl.playing ? ctl.stop() : ctl.play(); $("#b-play", root).textContent = ctl.playing ? "Pause" : "Play"; };
  $("#b-step", root).onclick = () => ctl.step().catch(ctl.onError);
  $("#stepn", root).onchange = (e) => (ctl.stepN = model === "original" ? Math.min(5, +e.target.value) : +e.target.value);
  $("#b-flood", root).onclick = () => ctl.flood(+flv.value).catch(ctl.onError);
  renderParams();
  await restart();
  return () => { ctl.destroy(); plate.destroy(); };
};

views.environment = async (root) => {
  root.innerHTML = `
  <header class="view-head"><h1><span class="city-name"></span> environment</h1>
  <p class="lede">Everything on this map is real data: OpenStreetMap roads, hospitals and metro lines, and SRTM 90 m elevation. The flood layer is a hydraulically connected bathtub model grown outward from the lowest ground: <span id="env-water"></span>.</p></header>
  <section class="workbench">
    <div class="plate-wrap plate-tall" id="env-plate"><canvas aria-label="City data layers"></canvas>
      <div class="plate-legend" id="env-legend"></div></div>
    <aside>
      <div class="panel"><h3>Layers</h3>
        <div class="field"><label><span><input type="checkbox" id="l-roads" checked> Road graph</span></label></div>
        <div class="field"><label><span><input type="checkbox" id="l-hazard"> Flood exposure of each road</span></label></div>
        <div class="field"><label><span><input type="checkbox" id="l-dem"> Elevation (SRTM 90 m)</span></label></div>
        <div class="field"><label><span><input type="checkbox" id="l-metro" checked> Metro lines</span></label></div>
        <div id="env-level"></div>
        <div class="stats" id="env-stats"></div>
      </div>
      <div class="panel"><h3>Datasets</h3><div id="env-data" class="small"></div></div>
    </aside>
  </section>
  <h2>Hospitals in the study area</h2>
  <div class="table-scroll" id="env-hosp"></div>`;
  await ensureBase();
  const net = S.net;
  $("#env-water", root).textContent = net.meta.water;
  const plate = new Plate($("#env-plate canvas", root), net, { showMetro: true, onHover: termTip });
  const [lo, hi] = levelRange();
  $("#env-level", root).innerHTML = slider("elv", "Show roads flooded at", lo.toFixed(1), hi.toFixed(1), 0.1, lo.toFixed(1), " m");
  const elv = bindOut(root, "elv", " m", (v) => v.toFixed(1));
  const upd = () => {
    plate.setOptions({ showRoads: $("#l-roads", root).checked, showHazard: $("#l-hazard", root).checked, showDem: $("#l-dem", root).checked, showMetro: $("#l-metro", root).checked });
    const L = +elv.value;
    plate.setLevel(L);
    const fl = net.edges.filter((e) => e.onset < L);
    const km = fl.reduce((a, e) => a + e.length, 0) / 1000;
    const full = S.service.at(Array.from({ length: net.edges.length }, (_, i) => i), null);
    $("#env-stats", root).innerHTML = `<div class="stat"><div class="v">${fl.length}</div><div class="k">road links under water</div></div><div class="stat"><div class="v">${km.toFixed(1)} km</div><div class="k">of ${net.meta.total_road_km} km</div></div>`;
    $("#env-legend", root).innerHTML = `<span><i style="background:#3C8DC4"></i>flooded at ${L.toFixed(1)} m</span>${$("#l-hazard", root).checked ? '<span><i style="background:rgba(80,160,220,.9)"></i>exposure (darker = floods earlier)</span>' : ""}<span><i class="sq" style="background:#F0624D"></i>hospital</span><span><i class="dot" style="background:#CFE0E8"></i>metro station</span>`;
  };
  root.querySelectorAll("input[type=checkbox]").forEach((c) => c.addEventListener("change", upd));
  elv.addEventListener("input", upd);
  upd();
  const m = net.meta;
  $("#env-data", root).innerHTML = Object.entries(m.sources).map(([k, v]) => `<p><b>${k[0].toUpperCase() + k.slice(1)}</b><br>${v}</p>`).join("") +
    `<p><b>Metro lines in OSM</b><br>${(net.metro_routes || []).map((r) => r[0]).filter((v, i, a) => v && a.indexOf(v) === i).join(", ") || "none"}</p><p><b>Processing</b><br>${m.raw_counts.osm_nodes.toLocaleString()} OSM nodes reduced to ${m.n_nodes} junctions and ${m.n_edges} links by splitting ways at intersections, keeping the largest connected component and contracting degree-2 nodes. Terminals snapped to the nearest junction.</p>`;
  const hs = net.terminals.filter((t) => t.kind === "hospital");
  $("#env-hosp", root).innerHTML = `<table><tr><th>Hospital</th><th>Local name</th><th>Beds (OSM)</th><th>Weight</th><th>Snap distance</th><th>Ground elevation</th></tr>${hs.map((h) => `<tr><td>${h.name}</td><td>${h.name_local || ""}</td><td>${h.beds ?? "–"}</td><td>${fmt(h.weight, 2)}</td><td>${h.snap_m} m</td><td>${fmt(net.nodes[h.node].z, 1)} m</td></tr>`).join("")}</table>`;
  return () => plate.destroy();
};

views.lab = async (root) => {
  root.innerHTML = `
  <header class="view-head"><h1>Algorithm lab</h1>
  <p class="lede">Run two models side by side from the same seed, step them together, flood both at once and score the networks they grow with the same metrics used in the experiments.</p></header>
  <div class="btn-row">
    <button class="btn" id="lab-new">Restart both</button><button class="btn go" id="lab-play">Play both</button><button class="btn ghost" id="lab-step">Step both</button>
    <button class="btn water" id="lab-flood">Flood both at</button><span id="lab-lv" style="min-width:260px"></span>
    <button class="btn ghost" id="lab-eval">Score both networks</button>
  </div>
  <section class="grid2">
    ${["a", "b"].map((s) => `<div>
      <div class="field" style="max-width:280px"><label for="lab-${s}-m">Model ${s.toUpperCase()}</label><select id="lab-${s}-m"><option value="tero" ${s === "a" ? "selected" : ""}>Tero 2010 solver</option><option value="harp" ${s === "b" ? "selected" : ""}>HARP (proposed)</option><option value="original">Original SlimeMould lattice</option></select></div>
      <div class="plate-wrap plate-mid" id="lab-${s}"><canvas></canvas><div class="plate-badge" id="lab-${s}-badge"></div></div>
      <div class="field" style="margin-top:10px;max-width:320px"><label for="lab-${s}-ov">Compare against</label><select id="lab-${s}-ov"><option value="">no baseline overlay</option><option value="steiner">Steiner tree (white)</option><option value="steiner_aug">Steiner + augmentation (white)</option><option value="sp_union">All-pairs Dijkstra union (white)</option><option value="access_spt">Nearest-hospital Dijkstra (white)</option></select></div>
    </div>`).join("")}
  </section>
  <section class="grid2" style="margin-top:20px">
    <div class="panel"><h3>Anatomy of one iteration</h3><ol class="anatomy" id="anat"></ol></div>
    <div class="panel"><h3>Scores</h3><div id="lab-scores" class="small muted">Press “Score both networks” to evaluate the current tube networks.</div></div>
  </section>`;
  await ensureBase();
  const [lo, hi] = levelRange();
  $("#lab-lv", root).innerHTML = slider("llv", "", lo.toFixed(1), hi.toFixed(1), 0.1, (lo + 0.3 * (hi - lo)).toFixed(1), " m");
  const llv = bindOut(root, "llv", " m", (v) => v.toFixed(1));
  const ctls = {};
  for (const s of ["a", "b"]) {
    const plate = new Plate($(`#lab-${s} canvas`, root), S.net, { onHover: termTip, particles: !reduceMotion });
    if (!reduceMotion) plate.animate(true);
    const c = new SimController({ plate });
    c.onState = (st) => {
      $(`#lab-${s}-badge`, root).innerHTML = st.model === "original" ? `<b>${st.reached}/${st.n_foods}</b>foods · step ${st.steps}` : `<b>${(100 * st.served).toFixed(1)}%</b>served · ${fmt(st.TL_km, 0)} km · it ${st.t}`;
      if (s === "b" || st.model !== "original") anatomy(st);
    };
    c.onError = (e) => { const el = $("#lab-scores", root); if (el) el.innerHTML = `<div class="notice error">${e.message}</div>`; };
    ctls[s] = c;
    $(`#lab-${s}-ov`, root).onchange = async (e) => {
      const m = e.target.value;
      plate.setOverlay(m ? (await result(m)).mask : null, "rgba(255,255,255,0.55)");
    };
  }
  const anatomy = (st) => {
    if (st.model === "original") return;
    const h = st.history.at(-1) || {};
    const p = st.params;
    const steps = [
      ["Pick flow pattern", p.demand_flow ? `${p.k_sources} demand-weighted sources → hospitals` : `${p.k_sources} random source–sink pair`],
      ["Solve Kirchhoff's law for node pressures", `${S.net.nodes.length} unknowns`],
      ["Flux per tube Q = D (pᵢ − pⱼ)/L", `max |Q| ${fmt(h.flux_max, 2)}`],
      ["Grow or shrink tubes dD/dt = f(|Q|) − D", `change ${h.change ? h.change.toExponential(1) : "–"}`],
      ["Extract network D > threshold", `${st.edges_in_network} links, ${fmt(st.TL_km, 0)} km`],
    ];
    $("#anat", root).innerHTML = steps.map(([a, b], i) => `<li class="${i === (st.t % 5) ? "on" : ""}">${a}<span class="val">${b}</span></li>`).join("");
  };
  const restart = async () => {
    for (const s of ["a", "b"]) {
      const c = ctls[s];
      c.model = $(`#lab-${s}-m`, root).value; c.seed = 0; c.params = {}; c.stepN = c.model === "original" ? 3 : 25;
      c.plate.setLevel(null);
    }
    await Promise.all(Object.values(ctls).map((c) => c.create()));
  };
  for (const s of ["a", "b"]) $(`#lab-${s}-m`, root).onchange = restart;
  $("#lab-new", root).onclick = restart;
  $("#lab-step", root).onclick = () => Promise.all(Object.values(ctls).map((c) => c.step()));
  $("#lab-play", root).onclick = () => {
    const on = !ctls.a.playing;
    Object.values(ctls).forEach((c) => (on ? c.play() : c.stop()));
    $("#lab-play", root).textContent = on ? "Pause both" : "Play both";
  };
  $("#lab-flood", root).onclick = () => Object.values(ctls).forEach((c) => c.model !== "original" && c.flood(+llv.value).catch(c.onError));
  $("#lab-eval", root).onclick = async () => {
    $("#lab-scores", root).innerHTML = "Scoring…";
    const r = await Promise.all(Object.values(ctls).map((c) => api(`/api/sim/${c.id}/evaluate`)));
    const rows = [["TL_km", "Network length (km)", 1], ["AD_stretch", "Access-distance stretch", 3], ["MD_stretch", "All-pairs distance stretch", 3], ["FT_length", "Fault tolerance", 3], ["hazard_exposure", "Flood exposure", 3], ["resilience_index", "Flood resilience index", 3], ["terminal_connectivity", "Terminal pairs connected", 3]];
    $("#lab-scores", root).innerHTML = `<table><tr><th>Metric</th><th>A · ${LABEL[ctls.a.model]}</th><th>B · ${LABEL[ctls.b.model]}</th></tr>${rows.map(([k, l, d]) => `<tr><td>${l}</td><td>${fmt(r[0][k], d)}</td><td>${fmt(r[1][k], d)}</td></tr>`).join("")}</table>`;
  };
  await restart();
  return () => Object.values(ctls).forEach((c) => { c.destroy(); c.plate.destroy(); });
};

views.analytics = async (root) => {
  await ensureBase();
  S.summary = await api("/api/summary").catch(() => null);
  const s = S.summary;
  if (!s || !s.main || !Object.keys(s.main).length) {
    root.innerHTML = `<header class="view-head"><h1>Results</h1></header><div class="notice">No stored results yet. Run the experiment pipeline or launch runs from the Experiments page.</div>`;
    return;
  }
  const order = ["harp", "tero", "original", "steiner", "steiner_hazard", "steiner_aug", "mst", "access_spt", "sp_union"].filter((m) => s.main[m]);
  const cols = [["TL_km", "Length km", 1, "min"], ["AD_stretch", "Access stretch", 3, "min"], ["MD_stretch", "Pair stretch", 3, "min"], ["FT_length", "Fault tol.", 3, "max"], ["hazard_exposure", "Exposure", 3, "min"], ["resilience_index", "Resilience", 3, "max"], ["terminal_connectivity", "Connected", 3, "max"], ["runtime_s", "Runtime s", 1, "min"]];
  const best = {};
  for (const [k, , , dir] of cols) {
    const vals = order.filter((m) => s.main[m].terminal_connectivity.mean >= 0.95 || k === "terminal_connectivity").map((m) => s.main[m][k].mean).filter((v) => v != null);
    best[k] = dir === "min" ? Math.min(...vals) : Math.max(...vals);
  }
  const cell = (a, d, k, m) => m && k === "MD_stretch" && s.main[m].terminal_connectivity.mean < 0.5 ? `<span class="muted">n/a, disconnected</span>` : a && a.mean != null ? `<span class="${Math.abs(a.mean - best[k]) < 1e-9 ? "best" : ""}">${fmt(a.mean, d)}</span>${a.n > 1 ? `<span class="muted"> ±${fmt(a.ci95, d)}</span>` : ""}` : "–";
  const t = s.tests || {};
  const testRow = (name, obj) => obj ? cols.filter(([k]) => obj[k]).map(([k, l]) => { const o = obj[k]; return `<tr><td>${name}</td><td>${l}</td><td>${o.n}</td><td>${o.mean_diff != null ? fmt(o.mean_diff, 3) : "–"}</td><td>${o.effect_rbc != null ? fmt(o.effect_rbc, 2) : "–"}</td><td>${o.p != null ? (o.p < 0.001 ? o.p.toExponential(1) : o.p.toFixed(3)) : "n/a"}</td></tr>`; }).join("") : "";
  root.innerHTML = `
  <header class="view-head"><h1>Results · ${cityName()}</h1>
  <p class="lede">All numbers below are read from ${s.n_runs} stored runs for ${cityName()}. Stochastic models use ${s.main.harp ? s.main.harp.TL_km.n : 10} seeds (original lattice: ${s.main.original ? s.main.original.TL_km.n : "–"}); intervals are 95% t-intervals across seeds. Underlined values are the best in each column among designs that connect at least 95% of terminal pairs.</p></header>
  <div class="table-scroll"><table>
    <tr><th>Method</th>${cols.map(([, l]) => `<th>${l}</th>`).join("")}</tr>
    ${order.map((m) => `<tr class="${m === "harp" ? "hl" : ""}"><td>${LABEL[m]}</td>${cols.map(([k, , d]) => `<td>${cell(s.main[m][k], d, k, m)}</td>`).join("")}</tr>`).join("")}
  </table></div>
  <p class="small muted">Stretch is network distance divided by the shortest distance on the full road graph. Fault tolerance is the share of network length that is not a bridge. Resilience is the mean share of demand still reaching a hospital across 24 water levels.</p>
  <section class="grid4" style="margin-top:26px">
    ${[["TL_km", "Network length (km)", 0], ["AD_stretch", "Access stretch, lower is better", 3], ["FT_length", "Fault tolerance", 2], ["resilience_index", "Flood resilience index", 3]].map(([k, l]) => `<div class="figure"><h3>${l}</h3><div id="bar-${k}"></div></div>`).join("")}
  </section>
  <h2>Cross-city evidence</h2>
  <p class="small muted" style="max-width:80ch">Paired Wilcoxon tests pooled over every city × seed pair. HARP's defaults and the k = 8 variant were fixed before any Indian data was used (they come from the project's earlier Nanjing calibration), so all five cities are out-of-sample for them.</p>
  <div class="table-scroll" id="pooled"></div>
  <h2>Transfer test: HARP with k = 8</h2>
  <p class="small muted" style="max-width:80ch">Averaging over more flow patterns per step (k) raised connectivity in the earlier calibration city. Here the same pre-registered change is evaluated on ${cityName()} with the main seeds, next to default HARP (k = 4) and Tero 2010.</p>
  <div class="table-scroll" id="heldout"></div>
  <h2>Service as the water rises</h2>
  <div class="figure chart-host"><div id="ch-flood"></div><div class="cap">Static networks under the connected-bathtub flood model: share of metro demand still connected to at least one hospital, relative to the full road graph at the same water level.</div></div>
  <h2>Online adaptation during a five-stage flood</h2>
  <div class="figure chart-host"><div id="ch-dyn"></div><div class="cap">The flood rises in five steps. Physarum models keep adapting between steps (200 iterations per step, after 1,200 iterations of initial growth); static designs do not. Shaded bands are ±1 s.d. over seeds. The y-axis starts above zero to show differences.</div></div>
  <div class="table-scroll" id="dyn-table" style="margin-top:12px"></div>
  <h2>Ablation of HARP components</h2>
  <div class="table-scroll" id="abl"></div>
  <h2>Parameter sensitivity</h2>
  <section class="grid4" id="sens"></section>
  <h2>Statistical tests</h2>
  <p class="small muted">Paired Wilcoxon signed-rank tests over seeds; mean difference is second method minus first; r is the matched-pairs rank-biserial effect size.</p>
  <div class="table-scroll"><table><tr><th>Comparison</th><th>Metric</th><th>n</th><th>Mean diff</th><th>r</th><th>p</th></tr>
  ${testRow("HARP vs Tero 2010", t.harp_vs_tero)}${testRow("HARP vs original", t.harp_vs_original)}
  ${testRow("HARP k = 8 vs Tero 2010", t.harp_k8_vs_tero)}${testRow("HARP k = 8 vs HARP", t.harp_k8_vs_harp)}
  ${["dynamic_auc_harp_full_vs_tero", "dynamic_auc_harp_k8_vs_tero"].filter((k) => t[k]).map((k) => `<tr><td>${k.includes("k8") ? "HARP k = 8" : "HARP"} vs Tero 2010 (rising flood)</td><td>Mean service</td><td>${t[k].n}</td><td>${fmt(t[k].mean_diff, 3)}</td><td>–</td><td>${t[k].p != null ? t[k].p.toFixed(3) : "n/a"}</td></tr>`).join("")}
  </table></div>
  <p class="btn-row" style="margin-top:20px"><a class="btn ghost" href="${cq("/api/export/summary.json")}">Download summary JSON</a><a class="btn ghost" href="${cq("/api/export/runs.csv")}">Download all runs as CSV</a></p>`;
  for (const k of ["TL_km", "AD_stretch", "FT_length", "resilience_index"]) {
    barChart($("#bar-" + k, root), { rows: order.map((m) => ({ label: LABEL[m], value: s.main[m][k].mean, err: s.main[m][k].ci95, muted: !["harp", "tero", "original"].includes(m), m })), highlight: (r) => r.m === "harp", fmtV: (v) => fmt(v, k === "TL_km" ? 0 : 2) });
  }
  const ho = { tero: s.main.tero, harp: s.main.harp, harp_k8: (s.transfer || {}).harp_k8 };
  if (!S.overview) S.overview = await api("/api/overview").catch(() => null);
  const ov = S.overview, pt = ov && ov.tests;
  const pRow = (name, obj) => obj ? cols.filter(([k]) => obj[k] && obj[k].p !== undefined && obj[k].mean_diff != null).map(([k, l]) => { const o = obj[k]; return `<tr><td>${name}</td><td>${l}</td><td>${o.n}</td><td>${fmt(o.mean_diff, 3)}</td><td>${o.wins}/${o.losses}</td><td>${o.p != null ? (o.p < 0.001 ? o.p.toExponential(1) : o.p.toFixed(3)) : "n/a"}</td></tr>`; }).join("") : "";
  $("#pooled", root).innerHTML = pt ? `<table><tr><th>Comparison (${Object.keys(ov.cities).length} cities)</th><th>Metric</th><th>pairs</th><th>Mean diff</th><th>wins/losses</th><th>p</th></tr>${pRow("HARP vs Tero 2010", pt.harp_vs_tero)}${pRow("HARP k = 8 vs Tero 2010", pt.harp_k8_vs_tero)}${pRow("HARP k = 8 vs HARP", pt.harp_k8_vs_harp)}${Object.entries(pt.dynamic_auc || {}).map(([k, o]) => `<tr><td>${k.includes("k8") ? "HARP k = 8" : "HARP"} vs Tero 2010 (rising flood)</td><td>Mean service</td><td>${o.n}</td><td>${fmt(o.mean_diff, 3)}</td><td>${o.wins}/${o.losses}</td><td>${o.p != null ? (o.p < 0.001 ? o.p.toExponential(1) : o.p.toFixed(3)) : "n/a"}</td></tr>`).join("")}</table>` : `<p class="muted">No cross-city summary yet.</p>`;
  const hoNames = { tero: "Tero 2010", harp: "HARP (default, k = 4)", harp_k8: "HARP k = 8" };
  $("#heldout", root).innerHTML = Object.keys(ho).length ? `<table><tr><th>Method (main seeds)</th>${cols.map(([, l]) => `<th>${l}</th>`).join("")}</tr>${Object.keys(hoNames).filter((k) => ho[k]).map((k) => `<tr class="${k === "harp_k8" ? "hl" : ""}"><td>${hoNames[k]}</td>${cols.map(([c, , d]) => `<td>${fmt(ho[k][c].mean, d)}<span class="muted"> ±${fmt(ho[k][c].ci95, d)}</span></td>`).join("")}</tr>`).join("")}</table>` : `<p class="muted">Transfer runs not found. Run <code>python -m physaroute.pipeline experiments transfer</code>.</p>`;
  const fc = s.flood_curves;
  lineChart($("#ch-flood", root), { series: order.filter((m) => fc[m]).map((m) => ({ x: fc[m].levels, y: fc[m].mean, band: m === "harp" || m === "tero" ? fc[m].std : null, color: COLOR[m], label: LABEL[m], width: m === "harp" ? 2.6 : 1.4 })), xLabel: "water level (m)", yLabel: "demand served", yMin: Math.max(0, Math.floor(Math.min(...order.filter((m) => fc[m]).flatMap((m) => fc[m].mean)) * 20) / 20 - 0.05), yMax: 1, height: 300, yFmt: (v) => (100 * v).toFixed(0) + "%" });
  const dyn = s.dynamic || {};
  const dynOrder = ["harp_full", "harp_k8", "tero", "no_boost", "cold_restart", "steiner", "steiner_aug", "sp_union", "steiner_resolve"].filter((k) => dyn[k]);
  if (dynOrder.length) {
    const lv = dyn[dynOrder[0]];
    const markers = lv.levels.map((L, i) => ({ x: lv.t[0] + i * (lv.t.length / lv.levels.length) * (lv.t[1] - lv.t[0]), label: `${L.toFixed(1)} m` }));
    const name = (k) => ({ harp_full: "HARP", harp_k8: "HARP k = 8", no_demand: "HARP without demand flow", no_hazard: "HARP without hazard term", no_multisource: "HARP with k = 1", tero: "Tero 2010", no_boost: "HARP without re-growth", cold_restart: "HARP cold restart" }[k] || LABEL[k]);
    lineChart($("#ch-dyn", root), { series: dynOrder.map((k) => ({ x: dyn[k].t, y: dyn[k].served_mean, band: dyn[k].n > 1 ? dyn[k].served_std : null, color: COLOR[k], label: name(k), width: k === "harp_full" ? 2.6 : 1.3, dash: ["steiner", "steiner_aug", "sp_union", "steiner_resolve"].includes(k) ? "4 3" : "" })), xLabel: "iteration", yLabel: "demand served", yMin: Math.max(0, Math.floor(Math.min(...dynOrder.flatMap((k) => dyn[k].served_mean)) * 20) / 20 - 0.05), yMax: 1, height: 300, markers, yFmt: (v) => (100 * v).toFixed(0) + "%", xFmt: (v) => fmt(v, 0) });
    $("#dyn-table", root).innerHTML = `<table><tr><th>Strategy</th><th>Mean service</th><th>Worst moment</th><th>Thick-tube service</th><th>Mean km during flood</th><th>Mean iterations to 99% thick service</th><th>Stages never recovered</th><th>Runs</th></tr>${dynOrder.map((k) => `<tr class="${k === "harp_full" ? "hl" : ""}"><td>${name(k)}</td><td>${(100 * dyn[k].service_auc.mean).toFixed(1)}%</td><td>${(100 * dyn[k].min_served.mean).toFixed(1)}%</td><td>${dyn[k].thick_auc ? (100 * dyn[k].thick_auc.mean).toFixed(1) + "%" : "–"}</td><td>${dyn[k].TL_during_flood ? fmt(dyn[k].TL_during_flood.mean, 0) : "–"}</td><td>${dyn[k].recovery_mean != null ? fmt(dyn[k].recovery_mean, 1) : "–"}</td><td>${dyn[k].recovery_events ? `${dyn[k].recovery_unrecovered}/${dyn[k].recovery_events}` : "static"}</td><td>${dyn[k].n}</td></tr>`).join("")}</table>`;
  }
  const ab = s.ablation_static || {};
  const abNames = { harp_full: "Full HARP", no_hazard: "without hazard aversion (α = 0)", no_demand: "without demand-to-hospital flow", no_multisource: "without multi-pattern averaging (k = 1)", no_boost: "without re-growth after damage", cold_restart: "with cold restart after damage" };
  $("#abl", root).innerHTML = `<table><tr><th>Variant</th><th>Length km</th><th>Access stretch</th><th>Fault tol.</th><th>Exposure</th><th>Resilience</th><th>Dynamic service</th></tr>${Object.keys(abNames).filter((k) => ab[k] || dyn[k]).map((k) => `<tr class="${k === "harp_full" ? "hl" : ""}"><td>${abNames[k]}</td><td>${ab[k] ? fmt(ab[k].TL_km.mean, 0) : "same as full"}</td><td>${ab[k] ? fmt(ab[k].AD_stretch.mean, 3) : "–"}</td><td>${ab[k] ? fmt(ab[k].FT_length.mean, 3) : "–"}</td><td>${ab[k] ? fmt(ab[k].hazard_exposure.mean, 3) : "–"}</td><td>${ab[k] ? fmt(ab[k].resilience_index.mean, 3) : "–"}</td><td>${dyn[k] ? (100 * dyn[k].service_auc.mean).toFixed(1) + "%" : "–"}</td></tr>`).join("")}</table>`;
  const sens = s.sensitivity || {};
  const sensNames = { alpha_hazard: "Hazard aversion α", I0: "Total flux I₀", mu: "Feedback exponent μ", k_sources: "Flow patterns k" };
  $("#sens", root).innerHTML = Object.keys(sens).filter((k) => sens[k].length).map((k) => `<div class="figure chart-host"><h3>${sensNames[k] || k}</h3><div id="sens-${k}"></div></div>`).join("");
  for (const k of Object.keys(sens)) {
    const rows = sens[k];
    if (!rows.length) continue;
    lineChart($("#sens-" + k, root), { series: [
      { x: rows.map((r) => r.value), y: rows.map((r) => r.resilience_index.mean), color: "#2F79AE", label: "resilience" },
      { x: rows.map((r) => r.value), y: rows.map((r) => r.FT_length.mean), color: "#D99A00", label: "fault tol." },
      { x: rows.map((r) => r.value), y: rows.map((r) => r.hazard_exposure.mean), color: "#C9452F", label: "exposure" },
    ], xLabel: k, height: 200, yMin: 0, yMax: 1 });
  }
};

views.method = async (root) => {
  root.innerHTML = methodology();
};

views.experiments = async (root) => {
  root.innerHTML = `
  <header class="view-head"><h1>Experiments</h1>
  <p class="lede">Launch reproducible batches. Every run is stored as JSON keyed by a hash of its method, seed and parameters, so repeating a configuration returns the stored result instead of recomputing it.</p></header>
  <section class="workbench">
    <div>
      <h2 style="margin-top:0">Run history</h2>
      <p class="small muted">Runs stored for <b class="city-name"></b>. Switch city in the sidebar to see the others.</p>
      <div class="field" style="max-width:320px"><label for="hf">Filter by method</label><select id="hf"><option value="">all methods</option></select></div>
      <div class="table-scroll" id="hist"><p class="muted">Loading run history…</p></div>
    </div>
    <aside>
      <div class="panel"><h3>New batch</h3>
        <div class="field"><label for="x-kind">Experiment</label><select id="x-kind"><option value="static">Static design + flood stress test</option><option value="dynamic">Rising flood with online adaptation</option></select></div>
        <div class="field"><label for="x-m">Method</label><select id="x-m">${["harp", "tero", "original", "steiner", "steiner_hazard", "steiner_aug", "sp_union", "access_spt", "mst", "steiner_resolve"].map((m) => `<option value="${m}">${LABEL[m]}</option>`).join("")}</select></div>
        <div class="field"><label for="x-seeds">Seeds (comma separated)</label><input type="text" id="x-seeds" value="0, 1, 2"></div>
        <div class="field"><label for="x-ov">Parameter overrides (JSON)</label><textarea id="x-ov" rows="3">{"alpha_hazard": 3}</textarea></div>
        <button class="btn" id="x-run">Run batch</button>
        <div id="x-msg" class="small" style="margin-top:10px"></div>
      </div>
      <div class="panel"><h3>Batches in this server session</h3><div id="jobs" class="small muted">None yet.</div></div>
      <div class="panel"><h3>Export</h3>
        <p class="btn-row"><a class="btn ghost" href="${cq("/api/export/runs.csv")}">All runs (CSV)</a><a class="btn ghost" href="${cq("/api/export/summary.json")}">Summary (JSON)</a></p>
        <p class="btn-row"><a class="btn ghost" href="${cq("/api/export/network.geojson?source=harp")}">HARP network (GeoJSON)</a><a class="btn ghost" href="${cq("/api/export/network.geojson?source=steiner")}">Steiner tree (GeoJSON)</a></p>
      </div>
    </aside>
  </section>`;
  let runs = [];
  const draw = () => {
    const f = $("#hf", root).value;
    const rows = runs.filter((r) => !f || r.method === f);
    $("#hist", root).innerHTML = `<table><tr><th>Created</th><th>Kind</th><th>Method</th><th>Seed</th><th>Overrides</th><th>Length km</th><th>Access stretch</th><th>Fault tol.</th><th>Resilience</th><th>Dyn. service</th><th></th></tr>${rows.slice(0, 400).map((r) => `<tr><td>${(r.created || "").replace("T", " ")}</td><td>${r.kind}</td><td>${r.label}</td><td>${r.seed}</td><td>${Object.keys(r.overrides || {}).length ? JSON.stringify(r.overrides) : "defaults"}</td><td>${fmt(r.TL_km, 1)}</td><td>${fmt(r.AD_stretch, 3)}</td><td>${fmt(r.FT_length, 3)}</td><td>${fmt(r.resilience_index, 3)}</td><td>${r.service_auc != null ? (100 * r.service_auc).toFixed(1) + "%" : "–"}</td><td><a href="${cq("/api/experiments/" + r.file)}" download>JSON</a></td></tr>`).join("")}</table>`;
  };
  const load = async () => {
    const d = await api("/api/experiments");
    runs = d.runs;
    const ms = [...new Set(runs.map((r) => r.method))];
    const sel = $("#hf", root), cur = sel.value;
    sel.innerHTML = `<option value="">all methods (${runs.length} runs)</option>` + ms.map((m) => `<option value="${m}">${LABEL[m] || m}</option>`).join("");
    sel.value = cur;
    draw();
    $("#jobs", root).innerHTML = d.jobs.length ? d.jobs.map((j) => `<p><span class="pill ${j.status === "finished" ? "ok" : j.status === "failed" ? "bad" : "run"}">${j.status}</span> ${LABEL[j.request.method] || j.request.method}, ${j.request.kind}, ${j.done}/${j.total} seeds${j.error ? `<br>${j.error}` : ""}</p>`).join("") : "None yet.";
    return d.jobs.some((j) => j.status === "running");
  };
  $("#hf", root).onchange = draw;
  let timer = null;
  const poll = async () => { const running = await load(); if (running) timer = setTimeout(poll, 2000); };
  $("#x-run", root).onclick = async () => {
    const msg = $("#x-msg", root);
    let ov = {};
    try { ov = JSON.parse($("#x-ov", root).value || "{}"); } catch (e) { msg.innerHTML = `<span class="pill bad">Overrides must be valid JSON, for example {"alpha_hazard": 3}</span>`; return; }
    const seeds = $("#x-seeds", root).value.split(",").map((x) => parseInt(x.trim(), 10)).filter((x) => Number.isInteger(x));
    try {
      await api("/api/experiments", { method: "POST", body: { kind: $("#x-kind", root).value, method: $("#x-m", root).value, seeds, overrides: ov } });
      msg.innerHTML = `<span class="pill run">Batch started</span>`;
      S.summary = null;
      clearTimeout(timer);
      poll();
    } catch (e) { msg.innerHTML = `<span class="pill bad">${e.message}</span>`; }
  };
  await poll();
  return () => clearTimeout(timer);
};

function fillCityNames() {
  document.querySelectorAll(".city-name").forEach((el) => (el.textContent = cityName()));
  const sub = $(".brand-sub");
  if (sub) sub.textContent = `Slime-mould networks for flood-resilient hospital access in ${cityName()}`;
  document.title = `PhysaRoute · ${cityName()} · Flood-resilient hospital access networks grown by Physarum`;
}

async function setCity(id, rerender = true) {
  if (!S.cities.some((c) => c.id === id && c.available)) return;
  if (id === S.city && S.net) return;
  S.city = id;
  try { localStorage.setItem("physaroute.city", id); } catch (e) {}
  const u = new URL(location.href);
  u.searchParams.set("city", id);
  history.replaceState(null, "", u);
  Object.assign(S, { net: null, service: null, summary: null, status: null, results: {} });
  const sel = $("#city-select");
  if (sel) sel.value = id;
  railStatus();
  if (rerender) await route();
}

async function initCities() {
  const d = await api("/api/cities");
  S.cities = d.cities;
  const avail = d.cities.filter((c) => c.available);
  let saved = null;
  try { saved = localStorage.getItem("physaroute.city"); } catch (e) {}
  const want = new URL(location.href).searchParams.get("city") || saved || d.default;
  S.city = (avail.find((c) => c.id === want) || avail.find((c) => c.id === d.default) || avail[0] || {}).id || null;
  const sel = $("#city-select");
  sel.innerHTML = d.cities.map((c) => `<option value="${c.id}" ${c.available ? "" : "disabled"}>${c.name}${c.available ? "" : " (data not built)"}</option>`).join("");
  sel.value = S.city;
  sel.disabled = false;
  sel.addEventListener("change", () => setCity(sel.value));
}

async function route() {
  const name = (location.hash || "#overview").slice(1);
  const fn = views[name] || views.overview;
  document.querySelectorAll(".tube-nav a").forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + (views[name] ? name : "overview")));
  if (cleanup) { try { cleanup(); } catch (e) {} cleanup = null; }
  showTip(null);
  view.innerHTML = "";
  scrollTo(0, 0);
  if (!S.city) { view.innerHTML = `<div class="notice error"><b>No city data has been built yet.</b> Run <code>python -m physaroute.pipeline data</code>.</div>`; return; }
  try { cleanup = (await fn(view)) || null; await ensureBase(); fillCityNames(); }
  catch (e) { view.innerHTML = `<div class="notice error"><b>This page could not load.</b> ${e.message}. Check that the server is running with <code>python -m physaroute.pipeline serve</code>.</div>`; }
  view.focus({ preventScroll: true });
}

async function railStatus() {
  try {
    const st = (S.status = await api("/api/status"));
    $("#rail-status").innerHTML = `<b>Server online</b> · ${cityName()}<br>${st.nodes.toLocaleString()} road junctions<br>${st.edges.toLocaleString()} road links<br>${st.demand} metro stations<br>${st.hospitals} hospitals<br>${st.runs} stored runs`;
  } catch (e) {
    $("#rail-status").textContent = "Server unreachable. Start it with python -m physaroute.pipeline serve.";
  }
}

addEventListener("hashchange", route);
initCities().then(() => { railStatus(); route(); }).catch((e) => {
  $("#rail-status").textContent = "Server unreachable. Start it with python -m physaroute.pipeline serve.";
  view.innerHTML = `<div class="notice error"><b>This page could not load.</b> ${e.message}</div>`;
});
