// Eclipsa calculator: every input from data/inputs.yaml as a slider, the model from model.js.
import { run } from "./model.js";

const MAIN = [
  "launch_price_usd_kg", "array_specific_power_w_kg", "radiator_kg_per_m2_side", "battery_specific_energy_wh_kg",
  "structure_fraction", "lifetime_years", "ground_electricity_usd_kwh", "ground_build_usd_per_kw",
  "ground_facility_life_years",
];
const LABELS = {
  launch_price_usd_kg: "Launch price", array_specific_power_w_kg: "Solar array, power per kg",
  radiator_kg_per_m2_side: "Radiator mass per m² per side", battery_specific_energy_wh_kg: "Battery energy per kg",
  structure_fraction: "Structure and margin", lifetime_years: "Module life",
  ground_electricity_usd_kwh: "Ground: electricity price", ground_build_usd_per_kw: "Ground: build cost per kW",
  ground_facility_life_years: "Ground: building life", cell_efficiency: "Solar cell efficiency",
  packing_factor: "Cell packing factor", array_eol_retention: "Array power left at end of life",
  pmad_efficiency: "Power electronics efficiency", pmad_specific_power_w_kg: "Power electronics, W per kg",
  bus_overhead_fraction: "Pumps, avionics, comms (share of IT)", battery_dod: "Battery depth of discharge",
  battery_roundtrip_efficiency: "Battery round-trip efficiency", chip_to_radiator_dt_k: "Chip → radiator temperature drop",
  radiator_emissivity: "Radiator emissivity", radiator_absorptivity: "Radiator solar absorptivity",
  radiator_sun_fraction: "Sunlight on the radiator", earth_view_factor: "Radiator view of Earth",
  earth_olr_w_m2: "Earth infrared", earth_albedo: "Earth albedo", radiator_fin_efficiency: "Radiator fin efficiency",
  server_kg_per_kw: "Server mass per kW", ground_pue: "Ground: PUE", solar_constant_w_m2: "Sunlight at Earth",
};
const LOG = new Set(["launch_price_usd_kg", "array_specific_power_w_kg", "ground_build_usd_per_kw"]);
const SPECIAL_RANGE = { launch_price_usd_kg: [50, 6000], lifetime_years: [3, 12], ground_facility_life_years: [8, 30] };

const data = await fetch("data/model.json").then((r) => r.json());
const IN = data.inputs;
const state = {};
let mode = "battery", orbitIdx = data.orbits.findIndex((o) => o.altitude_km === 650 && o.label.startsWith("Dawn"));

function range(name) {
  if (SPECIAL_RANGE[name]) return SPECIAL_RANGE[name];
  const s = IN[name], lo = Math.min(s.low, s.high), hi = Math.max(s.low, s.high);
  let a = lo - (hi - lo) * 0.5, b = hi + (hi - lo) * 0.5;
  if (LOG.has(name)) { a = lo / 2; b = hi * 2; }
  if (a < 0 || lo >= 0) a = Math.max(0, a);
  if (name === "ground_pue") a = Math.max(1, a);
  if (/fraction|efficiency|retention|emissivity|absorptivity|albedo|factor|dod/i.test(name)) b = Math.min(1, b);
  return [a, b];
}
const STEPS = 1000;
const toSlider = (name, x) => {
  const [a, b] = range(name);
  return LOG.has(name) ? (Math.log(x / a) / Math.log(b / a)) * STEPS : ((x - a) / (b - a)) * STEPS;
};
const fromSlider = (name, t) => {
  const [a, b] = range(name);
  return LOG.has(name) ? a * (b / a) ** (t / STEPS) : a + (b - a) * (t / STEPS);
};
function nice(x) {
  const ax = Math.abs(x);
  if (ax >= 1000) return Math.round(x).toLocaleString("en-US").replace(/,/g, " ");
  if (ax >= 100) return x.toFixed(0);
  if (ax >= 10) return x.toFixed(1);
  if (ax >= 1) return x.toFixed(2);
  return x.toFixed(3);
}

// ---------- build controls ----------
const varying = Object.keys(IN).filter((n) => IN[n].low !== IN[n].high);
const rest = varying.filter((n) => !MAIN.includes(n));
const mainBox = document.getElementById("calc-main"), moreBox = document.getElementById("calc-more");

function slider(name, box) {
  const s = IN[name];
  state[name] = s.base;
  const row = document.createElement("label");
  row.className = "ctl";
  const marks = ["low", "base", "high"].map((c) =>
    `<i class="mk mk-${c}" style="left:${(toSlider(name, s[c]) / STEPS) * 100}%" title="${c === "low" ? "pessimistic" : c === "high" ? "optimistic" : "base"}: ${nice(s[c])}"></i>`).join("");
  const src = (s.source || s.note || "").replace(/"/g, "&quot;");
  row.innerHTML = `<span class="ctl-top"><span class="ctl-name">${LABELS[name] || name}
      <em class="kind kind-${s.kind}" title="${src}">${s.kind}</em></span>
      <span class="ctl-val" title="${s.unit}"><b data-v="${name}"></b> ${s.unit.split(" (")[0].split(";")[0]}</span></span>
    <span class="track">${marks}<input type="range" min="0" max="${STEPS}" step="1" data-n="${name}"></span>`;
  box.appendChild(row);
  const inp = row.querySelector("input");
  inp.value = toSlider(name, s.base);
  inp.addEventListener("input", () => { state[name] = fromSlider(name, Number(inp.value)); update(); });
}
MAIN.forEach((n) => slider(n, mainBox));
rest.forEach((n) => slider(n, moreBox));

const orbitSel = document.getElementById("calc-orbit");
data.orbits.forEach((o, i) => orbitSel.add(new Option(`${o.label} · up to ${o.eclipse_max_min.toFixed(0)} min shadow`, i)));
orbitSel.value = orbitIdx;
orbitSel.addEventListener("change", () => { orbitIdx = Number(orbitSel.value); update(); });
document.querySelectorAll("[data-mode]").forEach((b) => b.addEventListener("click", () => {
  mode = b.dataset.mode;
  document.querySelectorAll("[data-mode]").forEach((x) => x.classList.toggle("on", x === b));
  update();
}));
document.querySelectorAll("[data-case]").forEach((b) => b.addEventListener("click", () => setCase(b.dataset.case)));

function setCase(c) {
  for (const n of varying) state[n] = c === "base" || n === "launch_price_usd_kg" ? IN[n].base : IN[n][c];
  syncSliders();
  update();
}
function syncSliders() {
  document.querySelectorAll("[data-n]").forEach((inp) => { inp.value = toSlider(inp.dataset.n, state[inp.dataset.n]); });
}

// ---------- share link: only changed inputs go into the URL hash ----------
function writeHash() {
  const p = new URLSearchParams();
  for (const n of varying) if (Math.abs(state[n] - IN[n].base) > 1e-9 * Math.abs(IN[n].base || 1)) p.set(n, +state[n].toPrecision(4));
  if (mode !== "battery") p.set("mode", mode);
  if (data.orbits[orbitIdx].altitude_km !== 650 || !data.orbits[orbitIdx].label.startsWith("Dawn")) p.set("orbit", orbitIdx);
  const h = p.toString();
  if (h) history.replaceState(null, "", `#calc?${h}`);
  else if (location.hash.startsWith("#calc?")) history.replaceState(null, "", "#calculator");
}
function readHash() {
  if (!location.hash.startsWith("#calc?")) return;
  const p = new URLSearchParams(location.hash.slice(6));
  for (const [k, val] of p) {
    if (k === "mode" && (val === "pause" || val === "battery")) mode = val;
    else if (k === "orbit" && data.orbits[Number(val)]) orbitIdx = Number(val);
    else if (k in state && Number.isFinite(Number(val))) state[k] = Number(val);
  }
  orbitSel.value = orbitIdx;
  document.querySelectorAll("[data-mode]").forEach((x) => x.classList.toggle("on", x.dataset.mode === mode));
  syncSliders();
  document.getElementById("calculator").scrollIntoView();
}

// ---------- results ----------
const PARTS = [["Compute", "mass_compute_kg"], ["Solar array", "mass_array_kg"], ["Batteries", "mass_battery_kg"],
  ["Radiators", "mass_radiator_kg"], ["Power electronics", "mass_pmad_kg"], ["Structure", "mass_structure_kg"]];
const $ = (id) => document.getElementById(id);

function update() {
  for (const n of varying) document.querySelector(`[data-v="${n}"]`).textContent = nice(state[n]);
  const fixed = Object.fromEntries(Object.entries(IN).map(([n, s]) => [n, s.base]));
  const o = data.orbits[orbitIdx];
  const v = { ...fixed, ...state, altitude_km: o.altitude_km, eclipse_max_min: o.eclipse_max_min,
    eclipse_annual_fraction: o.eclipse_annual_fraction };
  const r = run(v, mode);
  if (r.error) { $("r-be").textContent = "–"; $("r-mini").textContent = r.error; $("r-verdict").textContent = r.error; return; }
  const ratio = r.launch_to_ground_ratio;
  $("r-be").textContent = `$${nice(r.breakeven_launch_usd_kg)}`;
  $("r-mini").innerHTML = `Break-even <b>$${nice(r.breakeven_launch_usd_kg)}/kg</b> · ${nice(r.kg_per_kw)} kg/kW · ${ratio > 1 ? `launch ${nice(ratio)}× ground` : "orbit can win"}`;
  $("r-verdict").innerHTML = ratio > 1
    ? `At <b>$${nice(state.launch_price_usd_kg)}/kg</b>, launch alone costs <b>${nice(ratio)}×</b> what the ground data center costs (chips excluded). Orbit loses.`
    : `At <b>$${nice(state.launch_price_usd_kg)}/kg</b>, launch costs <b>${nice(ratio * 100)} %</b> of the ground data center. Orbit can win if building the satellite fits in the remaining <b>$${nice(r.breakeven_launch_usd_kg - state.launch_price_usd_kg)}/kg</b>.`;
  $("r-verdict").className = ratio > 1 ? "verdict lose" : "verdict win";
  $("r-kg").textContent = nice(r.kg_per_kw);
  $("r-mass").textContent = nice(r.mass_total_kg / 1000);
  $("r-array").textContent = nice(r.array_area_m2);
  $("r-rad").textContent = nice(r.radiator_area_m2);
  $("r-bat").textContent = nice(r.battery_kwh);
  $("r-orbit").textContent = nice(r.orbit_launch_usd_kw_yr);
  $("r-ground").textContent = nice(r.ground_usd_kw_yr);
  $("r-bar").innerHTML = PARTS.map(([lab, key], i) =>
    `<span class="seg s${i}" style="flex:${r[key]}" title="${lab}: ${nice(r[key] / 1000)} t"></span>`).join("");
  $("r-legend").innerHTML = PARTS.map(([lab, key], i) =>
    `<span><i class="sw s${i}"></i>${lab} ${nice((100 * r[key]) / r.mass_total_kg)} %</span>`).join("");
  writeHash();
}

readHash();
update();
window.addEventListener("hashchange", () => { readHash(); update(); });
