"""Phase 3 checks against Cooper & Nikas, arXiv:2611.19726, Table 2 (dawn-dusk SSO, 06:00 plane).

The paper uses a mean Sun and the best fixed plane; we step a real Sun through 2026, so we allow a
few percent difference (the equation of time moves the true Sun up to ~4° from the mean Sun).
"""
import math

import numpy as np
import pytest

from eclipsa.orbits import (beta_eclipse_minutes, in_shadow, simulate_sso_year,
                            sso_inclination_deg, sun_position_km, AU)

# altitude: (inclination deg, longest eclipse min, eclipse days/yr, eclipse hours/yr)
PAPER = {
    550: (97.59, 21.7, 97, 424),
    800: (98.60, 16.9, 74, 234),
    1000: (99.48, 13.0, 56, 130),
    1200: (None, 8.7, 36, 54),
}


@pytest.mark.parametrize("h", [550, 800, 1000])
def test_sso_inclination(h):
    assert abs(sso_inclination_deg(h) - PAPER[h][0]) < 0.02


@pytest.mark.parametrize("h", sorted(PAPER))
def test_dawn_dusk_year_matches_paper(h):
    r = simulate_sso_year(h)
    _, max_min, days, hours = PAPER[h]
    assert math.isclose(r["max_eclipse_min"], max_min, rel_tol=0.03)
    assert math.isclose(r["eclipse_days"], days, rel_tol=0.10)
    assert math.isclose(r["eclipse_hours_per_year"], hours, rel_tol=0.06)


# Paper: a fixed dawn-dusk plane is eclipse-free all year from about 1 400 km.
def test_eclipse_free_at_1400_km():
    assert simulate_sso_year(1400)["eclipse_hours_per_year"] == 0


# research/orbits-links-prior-work.md: max eclipse at β = 0 is 35.6 min at 550 km.
def test_beta_zero_eclipse():
    assert math.isclose(beta_eclipse_minutes(550, 0.0), 35.6, rel_tol=0.01)


# Sun distance: perihelion ~0.9833 AU in early January, aphelion ~1.0167 AU in early July.
def test_sun_distance_extremes():
    jd_jan3 = 2461043.5   # 2026-01-03
    jd_jul6 = 2461227.5   # 2026-07-06
    d1 = np.linalg.norm(sun_position_km(jd_jan3)) / AU
    d2 = np.linalg.norm(sun_position_km(jd_jul6)) / AU
    assert abs(d1 - 0.9833) < 0.001 and abs(d2 - 1.0167) < 0.001


# The true umbra cone is a little narrower than the cylinder, so conical eclipses are shorter.
def test_conical_shadow_inside_cylinder():
    r_sun = np.array([[AU, 0.0, 0.0]])
    sat = np.array([[-7000.0, 6370.0, 0.0]])   # just inside the cylinder edge
    assert in_shadow(sat, r_sun, "cylindrical")[0]
    assert not in_shadow(sat, r_sun, "conical")[0]


# The 06:00 plane has its eclipse season around the December solstice (Cooper & Nikas),
# the mirror 18:00 plane around June. Run starts on 1 July 2026, so December 21 is day ~173.
def test_eclipse_season_timing():
    dec = np.nonzero(simulate_sso_year(650, ltan_hours=6.0)["per_day_max_min"])[0]
    jun = np.nonzero(simulate_sso_year(650, ltan_hours=18.0, start_jd=2461041.5)["per_day_max_min"])[0]
    assert 120 < dec.mean() < 225     # around day 173 from 1 July = 21 December
    assert 120 < jun.mean() < 225     # around day 171 from 1 January = 21 June
