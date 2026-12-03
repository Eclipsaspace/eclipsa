"""Eclipsa Phase 3 – real orbits and Earth's shadow.

Two tools:
1. simulate_sso_year(): a designed sun-synchronous orbit, stepped through a whole year with a real
   (non-mean) Sun, to get eclipse length per orbit, eclipse days per year and eclipse hours per year.
2. real satellites: CelesTrak OMM data propagated with SGP4, with the same shadow test.

Everything is written out in docs/orbits.md.
"""
import json
import math
import time
from pathlib import Path

import numpy as np

R_EARTH = 6378.137          # km
MU = 398600.4418            # km^3/s^2
J2 = 1.08262668e-3
R_SUN = 696000.0            # km
AU = 149597870.7            # km
SIDEREAL_YEAR_DAYS = 365.2422
JD_J2000 = 2451545.0

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache"


# ---------- Sun ----------

def sun_position_km(jd):
    """Geocentric Sun position (mean equator and equinox of date), km.

    Low-precision formula of the Astronomical Almanac (accuracy ~0.01° 1950–2050).
    jd may be a numpy array. Returns array (..., 3).
    """
    n = np.asarray(jd, dtype=float) - JD_J2000
    L = np.radians(280.460 + 0.9856474 * n)
    g = np.radians(357.528 + 0.9856003 * n)
    lam = L + np.radians(1.915) * np.sin(g) + np.radians(0.020) * np.sin(2 * g)
    eps = np.radians(23.439 - 0.0000004 * n)
    r = (1.00014 - 0.01671 * np.cos(g) - 0.00014 * np.cos(2 * g)) * AU
    return np.stack([r * np.cos(lam), r * np.cos(eps) * np.sin(lam), r * np.sin(eps) * np.sin(lam)], axis=-1)


def mean_sun_ra(jd):
    """Right ascension of the mean Sun (= mean longitude), radians."""
    n = np.asarray(jd, dtype=float) - JD_J2000
    return np.radians((280.460 + 0.9856474 * n) % 360.0)


# ---------- shadow ----------

def in_shadow(r_sat, r_sun, model="cylindrical"):
    """Boolean array: is the satellite in Earth's shadow?

    cylindrical: umbra = cylinder of Earth's radius behind Earth (the model in Cooper & Nikas).
    conical:     true umbra cone, using the Sun's real size and distance (slightly shorter eclipses).
    """
    s_hat = r_sun / np.linalg.norm(r_sun, axis=-1, keepdims=True)
    along = np.sum(r_sat * s_hat, axis=-1)                   # distance toward the Sun
    perp = np.linalg.norm(r_sat - along[..., None] * s_hat, axis=-1)
    behind = along < 0
    if model == "cylindrical":
        return behind & (perp < R_EARTH)
    if model == "conical":
        d_sun = np.linalg.norm(r_sun, axis=-1)
        alpha = np.arcsin((R_SUN - R_EARTH) / d_sun)          # umbra half-angle
        radius_at = R_EARTH - (-along) * np.tan(alpha)        # umbra radius at the satellite's depth
        return behind & (perp < radius_at)
    raise ValueError("model must be 'cylindrical' or 'conical'")


# ---------- sun-synchronous orbit ----------

def sso_inclination_deg(altitude_km):
    """Inclination at which J2 turns the orbit plane once per year (sun-synchronous)."""
    a = R_EARTH + altitude_km
    n = math.sqrt(MU / a ** 3)                                # rad/s
    raan_rate = 2 * math.pi / (SIDEREAL_YEAR_DAYS * 86400)    # rad/s
    cos_i = -raan_rate / (1.5 * n * J2 * (R_EARTH / a) ** 2)
    return math.degrees(math.acos(cos_i))


def period_min(altitude_km):
    a = R_EARTH + altitude_km
    return 2 * math.pi * math.sqrt(a ** 3 / MU) / 60


def beta_eclipse_minutes(altitude_km, beta_deg):
    """Analytic eclipse length for a circular orbit at Sun-beta angle β (cylindrical shadow)."""
    h, R = altitude_km, R_EARTH
    x = math.sqrt(h * h + 2 * R * h) / ((R + h) * math.cos(math.radians(beta_deg)))
    if x >= 1:
        return 0.0
    return math.acos(x) / math.pi * period_min(altitude_km)


def circular_orbit_positions(altitude_km, inc_deg, raan0_rad, t_s, raan_rate):
    """ECI positions of a circular orbit whose node turns at raan_rate (rad/s)."""
    a = R_EARTH + altitude_km
    n = math.sqrt(MU / a ** 3)
    u = n * t_s
    raan = raan0_rad + raan_rate * t_s
    i = math.radians(inc_deg)
    cu, su, cO, sO = np.cos(u), np.sin(u), np.cos(raan), np.sin(raan)
    return a * np.stack([cO * cu - sO * su * math.cos(i), sO * cu + cO * su * math.cos(i), su * math.sin(i)], axis=-1)


def simulate_sso_year(altitude_km, ltan_hours=6.0, start_jd=2461222.5, days=365, step_s=10.0,
                      shadow="cylindrical"):
    """Step a sun-synchronous orbit through `days` days.

    ltan_hours: local time of the ascending node. 6 = the 06:00 dawn-dusk plane used by Cooper & Nikas
    (eclipse season around the December solstice); 18 gives the mirror plane with its season in June.
    start_jd default = 2026-07-01 00:00 UT, so the December season sits in the middle of the run.
    Returns a dict with eclipse statistics.
    """
    inc = sso_inclination_deg(altitude_km)
    raan_rate = 2 * math.pi / (SIDEREAL_YEAR_DAYS * 86400)
    raan0 = float(mean_sun_ra(start_jd)) + math.radians((ltan_hours - 12.0) * 15.0)

    shadow_flags = []
    chunk_s = 86400.0
    t0 = 0.0
    total_s = days * 86400.0
    while t0 < total_s:
        t = np.arange(t0, min(t0 + chunk_s, total_s), step_s)
        r_sat = circular_orbit_positions(altitude_km, inc, raan0, t, raan_rate)
        r_sun = sun_position_km(start_jd + t / 86400.0)
        shadow_flags.append(in_shadow(r_sat, r_sun, shadow))
        t0 += chunk_s
    flags = np.concatenate(shadow_flags)

    # contiguous eclipse passes
    edges = np.diff(flags.astype(np.int8))
    starts = list(np.where(edges == 1)[0] + 1)
    ends = list(np.where(edges == -1)[0] + 1)
    if flags[0]:
        starts = [0] + starts
    if flags[-1]:
        ends = ends + [len(flags)]
    durations_min = (np.array(ends) - np.array(starts)) * step_s / 60.0 if starts else np.array([])
    day_of_pass = (np.array(starts) * step_s / 86400.0).astype(int) if starts else np.array([], int)

    per_day_max = np.zeros(days)
    for d, m in zip(day_of_pass, durations_min):
        per_day_max[d] = max(per_day_max[d], m)

    return {
        "altitude_km": altitude_km,
        "inclination_deg": inc,
        "period_min": period_min(altitude_km),
        "ltan_hours": ltan_hours,
        "shadow_model": shadow,
        "max_eclipse_min": float(durations_min.max()) if len(durations_min) else 0.0,
        "eclipse_days": int(np.count_nonzero(per_day_max > 0)),
        "eclipse_hours_per_year": float(flags.sum() * step_s / 3600.0),
        "annual_eclipse_fraction": float(flags.mean()),
        "per_day_max_min": per_day_max,
    }


# ---------- real satellites (CelesTrak + SGP4) ----------

CELESTRAK_URL = "https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=json"


def fetch_group(group, max_age_h=2.0):
    """Download a CelesTrak GP group as OMM JSON, with a local cache.

    CelesTrak updates every 2 hours and refuses repeated downloads, so we never ask more often.
    """
    import urllib.request
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{group}.json"
    if path.exists() and time.time() - path.stat().st_mtime < max_age_h * 3600:
        return json.loads(path.read_text())
    req = urllib.request.Request(CELESTRAK_URL.format(group=group), headers={"User-Agent": "eclipsa-research"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            text = resp.read().decode("utf-8")
    except Exception:
        if path.exists():                       # e.g. a file saved by hand from the browser
            return json.loads(path.read_text())
        raise
    data = json.loads(text)                         # fails loudly on an error page
    path.write_text(text)
    return data


def satrec_from_omm(record):
    from sgp4.api import Satrec
    from sgp4 import omm
    sat = Satrec()
    omm.initialize(sat, record)
    return sat


def shadow_fraction_sgp4(record, start_jd, hours=24.0, step_s=30.0, shadow="cylindrical"):
    """Share of time a real satellite spends in Earth's shadow over `hours` from start_jd."""
    sat = satrec_from_omm(record)
    t = np.arange(0, hours * 3600.0, step_s)
    jd = start_jd + t / 86400.0
    jd_int = np.floor(jd)
    err, r, _ = sat.sgp4_array(jd_int, jd - jd_int)
    ok = err == 0
    if not ok.any():
        return None
    r_sun = sun_position_km(jd[ok])
    return float(in_shadow(r[ok], r_sun, shadow).mean())


def ltan_hours_from_omm(record):
    """Local time of the ascending node at epoch (hours), from RAAN and the mean Sun."""
    from datetime import datetime, timezone
    epoch = datetime.fromisoformat(record["EPOCH"].replace("Z", "")).replace(tzinfo=timezone.utc)
    jd = epoch.timestamp() / 86400.0 + 2440587.5
    raan = math.radians(float(record["RA_OF_ASC_NODE"]))
    diff = (raan - float(mean_sun_ra(jd))) % (2 * math.pi)
    return (12.0 + math.degrees(diff) / 15.0) % 24.0
