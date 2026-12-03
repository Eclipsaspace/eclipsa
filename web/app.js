// Eclipsa – live globe: Earth, its shadow, real satellites (SGP4 in the browser).
// Frame: ECI (x to vernal equinox, z to north pole) mapped to three.js as (x, z, -y), 1 unit = 1 Earth radius.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import * as satellite from "satellite.js";
import { feature } from "topojson-client";

const R_EARTH = 6378.137;
const MU = 398600.4418;
const J2 = 1.08262668e-3;
const DEG = Math.PI / 180;

const el = document.getElementById("globe");
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setClearColor(0x000000, 1);
el.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 200);
camera.position.set(2.6, 1.4, 4.6);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.enablePan = false;
controls.minDistance = 1.8;
controls.maxDistance = 12;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.25;

function resize() {
  const w = el.clientWidth, h = el.clientHeight;
  renderer.setSize(w, h);
  camera.aspect = w / h;
  // Portrait screens: zoom out so the globe fits the width (~85 %), and sit it under the headline.
  camera.zoom = Math.min(1, 1.4 * camera.aspect);
  camera.setViewOffset(w, h, w > 900 ? -w * 0.14 : 0, w > 900 ? 0 : -h * 0.1, w, h);
  camera.updateProjectionMatrix();
}
window.addEventListener("resize", resize);
resize();

const eci = (x, y, z) => new THREE.Vector3(x, z, -y);

// ---------- Sun (Astronomical Almanac low-precision, same as eclipsa/orbits.py) ----------
function jdOf(date) { return date.getTime() / 86400000 + 2440587.5; }
function sunDir(date) {
  const n = jdOf(date) - 2451545.0;
  const L = (280.460 + 0.9856474 * n) * DEG;
  const g = (357.528 + 0.9856003 * n) * DEG;
  const lam = L + 1.915 * DEG * Math.sin(g) + 0.020 * DEG * Math.sin(2 * g);
  const eps = (23.439 - 0.0000004 * n) * DEG;
  return eci(Math.cos(lam), Math.cos(eps) * Math.sin(lam), Math.sin(eps) * Math.sin(lam)).normalize();
}
function meanSunRA(date) {
  const n = jdOf(date) - 2451545.0;
  return ((280.460 + 0.9856474 * n) % 360) * DEG;
}

// ---------- Earth: dark sphere lit by the Sun, coastlines, graticule ----------
const earthGroup = new THREE.Group();       // rotates with Earth (ECEF)
scene.add(earthGroup);

const sunUniform = { value: new THREE.Vector3(1, 0, 0) };
const earthMat = new THREE.ShaderMaterial({
  uniforms: { sun: sunUniform },
  vertexShader: `varying vec3 vN; void main(){ vN = normalize(mat3(modelMatrix) * normal);
    gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform vec3 sun; varying vec3 vN; void main(){
    float d = dot(normalize(vN), sun);
    float day = smoothstep(-0.08, 0.25, d);
    vec3 night = vec3(0.018), lit = vec3(0.13);
    gl_FragColor = vec4(mix(night, lit, day), 1.0); }`,
});
earthGroup.add(new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64), earthMat));

function lonLatToVec(lon, lat, r = 1.0015) {
  const cl = Math.cos(lat * DEG);
  return eci(r * cl * Math.cos(lon * DEG), r * cl * Math.sin(lon * DEG), r * Math.sin(lat * DEG));
}
// graticule
const gratPts = [];
for (let lat = -60; lat <= 60; lat += 30) for (let lon = -180; lon < 180; lon += 2)
  gratPts.push(lonLatToVec(lon, lat, 1.001), lonLatToVec(lon + 2, lat, 1.001));
for (let lon = -180; lon < 180; lon += 30) for (let lat = -88; lat < 88; lat += 2)
  gratPts.push(lonLatToVec(lon, lat, 1.001), lonLatToVec(lon, lat + 2, 1.001));
earthGroup.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(gratPts),
  new THREE.LineBasicMaterial({ color: 0x1c1c1c })));

fetch("https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-110m.json")
  .then((r) => r.json())
  .then((topo) => {
    const land = feature(topo, topo.objects.land);
    const pts = [];
    for (const f of land.features) {
      const polys = f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates;
      for (const poly of polys) for (const ring of poly)
        for (let i = 0; i < ring.length - 1; i++) pts.push(lonLatToVec(...ring[i]), lonLatToVec(...ring[i + 1]));
    }
    earthGroup.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts),
      new THREE.LineBasicMaterial({ color: 0x8c8c8c, transparent: true, opacity: 0.85 })));
  })
  .catch(() => {});

// ---------- Earth's shadow (cylindrical umbra, as in the model) ----------
const SHADOW_LEN = 9;
const shadowGeo = new THREE.CylinderGeometry(1, 1, SHADOW_LEN, 64, 1, true);
shadowGeo.translate(0, SHADOW_LEN / 2, 0);
const shadow = new THREE.Mesh(shadowGeo, new THREE.MeshBasicMaterial({
  color: 0xffffff, transparent: true, opacity: 0.035, side: THREE.DoubleSide, depthWrite: false }));
scene.add(shadow);

// ---------- Eclipsa reference orbit: 650 km, sun-synchronous, 06:00 ascending node ----------
const ALT = 650, A = R_EARTH + ALT;
const n0 = Math.sqrt(MU / A ** 3);
const INC = Math.acos(-(2 * Math.PI / (365.2422 * 86400)) / (1.5 * n0 * J2 * (R_EARTH / A) ** 2));
const orbitLine = new THREE.LineLoop(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xf2f2f2, transparent: true, opacity: 0.55 }));
scene.add(orbitLine);
const module = new THREE.Mesh(new THREE.SphereGeometry(0.018, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }));
const moduleRing = new THREE.Mesh(new THREE.RingGeometry(0.03, 0.036, 32), new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide }));
scene.add(module, moduleRing);

function orbitPoint(raan, u) {
  const r = A / R_EARTH, ci = Math.cos(INC), si = Math.sin(INC);
  return eci(r * (Math.cos(raan) * Math.cos(u) - Math.sin(raan) * Math.sin(u) * ci),
             r * (Math.sin(raan) * Math.cos(u) + Math.cos(raan) * Math.sin(u) * ci),
             r * Math.sin(u) * si);
}

// ---------- real satellites ----------
let sats = [], kinds = [], positions, colors, points;
const COL_S = new THREE.Color(0x6e6e6e), COL_S_DARK = new THREE.Color(0x262626);
const COL_D = new THREE.Color(0xf2f2f2), COL_D_DARK = new THREE.Color(0x4a4a4a);

fetch("data/sats.json").then((r) => r.json()).then((data) => {
  const epochMs = (data.meta.data_epoch_jd - 2440587.5) * 86400000;
  document.getElementById("data-date").textContent = new Date(epochMs).toISOString().slice(0, 10);
  for (const [kind, , l1, l2] of data.sats) {
    try { sats.push(satellite.twoline2satrec(l1, l2)); kinds.push(kind); } catch (e) { /* skip */ }
  }
  positions = new Float32Array(sats.length * 3);
  colors = new Float32Array(sats.length * 3);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  points = new THREE.Points(geo, new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, vertexColors: true }));
  scene.add(points);
  updateSats(simDate, true);
});

let cursor = 0;
function updateSats(date, all = false) {
  if (!points) return;
  const s = sunDir(date);
  const N = sats.length, batch = all ? N : Math.ceil(N / 4);
  for (let k = 0; k < batch; k++) {
    const i = (cursor + k) % N;
    const pv = satellite.propagate(sats[i], date);
    if (!pv.position) { positions[3 * i] = positions[3 * i + 1] = positions[3 * i + 2] = 0; continue; }
    const p = pv.position;
    const v = eci(p.x / R_EARTH, p.y / R_EARTH, p.z / R_EARTH);
    positions[3 * i] = v.x; positions[3 * i + 1] = v.y; positions[3 * i + 2] = v.z;
  }
  cursor = (cursor + batch) % N;
  // shadow test + colours + live share for all satellites
  let sl = 0, slDark = 0, dd = 0, ddDark = 0;
  const tmp = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    tmp.set(positions[3 * i], positions[3 * i + 1], positions[3 * i + 2]);
    if (tmp.lengthSq() === 0) continue;
    const along = tmp.dot(s);
    const dark = along < 0 && tmp.clone().addScaledVector(s, -along).lengthSq() < 1;
    const c = kinds[i] === "s" ? (dark ? COL_S_DARK : COL_S) : (dark ? COL_D_DARK : COL_D);
    colors[3 * i] = c.r; colors[3 * i + 1] = c.g; colors[3 * i + 2] = c.b;
    if (kinds[i] === "s") { sl++; if (dark) slDark++; } else { dd++; if (dark) ddDark++; }
  }
  points.geometry.attributes.position.needsUpdate = true;
  points.geometry.attributes.color.needsUpdate = true;
  document.getElementById("sl-shadow").textContent = sl ? `${Math.round((100 * slDark) / sl)} %` : "–";
  document.getElementById("dd-shadow").textContent = dd ? `${Math.round((100 * ddDark) / dd)} %` : "–";
}

// ---------- time ----------
let speed = 60, simMs = Date.now(), last = performance.now(), simDate = new Date(simMs);
document.querySelectorAll(".speed button").forEach((b) => b.addEventListener("click", () => {
  speed = Number(b.dataset.speed);
  document.querySelectorAll(".speed button").forEach((x) => x.classList.toggle("on", x === b));
}));
const timeEl = document.getElementById("sim-time");

const up = new THREE.Vector3(0, 1, 0);
function frame(now) {
  const dt = Math.min(now - last, 100); last = now;
  simMs += dt * speed;
  simDate = new Date(simMs);

  const s = sunDir(simDate);
  sunUniform.value.copy(s);
  earthGroup.rotation.y = satellite.gstime(simDate);       // Earth turns under the stars
  shadow.quaternion.setFromUnitVectors(up, s.clone().negate());

  // reference orbit: plane fixed to the mean Sun (sun-synchronous), node at 06:00 local time
  const raan = meanSunRA(simDate) - Math.PI / 2;
  const pts = [];
  for (let k = 0; k < 180; k++) pts.push(orbitPoint(raan, (k / 180) * 2 * Math.PI));
  orbitLine.geometry.setFromPoints(pts);
  const u = (simMs / 1000) * n0;
  module.position.copy(orbitPoint(raan, u));
  moduleRing.position.copy(module.position);
  moduleRing.lookAt(camera.position);

  updateSats(simDate);
  timeEl.textContent = simDate.toISOString().slice(0, 16).replace("T", " ") + " UTC";

  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
