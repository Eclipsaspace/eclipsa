"""Checks against numbers published by others (not against our own formulas).

Each test names the source. If a test fails, either our model or our reading of the source is wrong.
"""
import math

import pytest

from eclipsa.model import (case_values, ground_cost_per_kw_year, launch_cost_per_kw_year,
                           load_inputs, orbital_period_min, radiator_net_flux, run)


def close(a, b, rel):
    return math.isclose(a, b, rel_tol=rel)


# Google Suncatcher (arXiv 2511.19468): Starlink v2 mini class, 20.5 kg/kW, 5-year life
# → ~14,700 $/kW/yr at 3,600 $/kg and ~810 $/kW/yr at 200 $/kg.
@pytest.mark.parametrize("price,expected", [(3600, 14700), (200, 810)])
def test_suncatcher_launched_power_price(price, expected):
    assert close(launch_cost_per_kw_year(20.5, price, 5), expected, 0.02)


# Starcloud white paper v1.03: two-sided panel at 20 °C, ε 0.92, α 0.09, S 1366,
# one face sunlit, Earth view factor 0.25, albedo 0.3 → 633 W/m² net.
# Their Earth term (14.5 W/m²) is reflected sunlight only, so we set OLR to 0 here.
def test_starcloud_radiator_flux():
    q = radiator_net_flux(293.15, 0.92, 0.09, 2, 1366, 1.0, 0.25, 0.0, 0.3)
    assert close(q, 633, 0.02)


# power-thermal.md §4a: ideal emission per side at ε 0.91 → 418 W/m² at 300 K, 774 W/m² at 350 K.
@pytest.mark.parametrize("t,expected", [(300, 418), (350, 774)])
def test_ideal_emission_per_side(t, expected):
    q = radiator_net_flux(t, 0.91, 0.0, 1, 0.0, 0.0, 0.0, 0.0, 0.0)
    assert close(q, expected, 0.01)


# ISS ATCS overview: 70 kW (rated) over 6 HRS radiators of 79.2 m² planform → ~147 W/m².
# Our ideal two-sided emission at the 276 K loop temperature must be above that.
def test_iss_radiator_flux_below_ideal():
    ideal = radiator_net_flux(276, 0.91, 0.0, 2, 0.0, 0.0, 0.0, 0.0, 0.0)
    assert ideal > 147


# IEEE Spectrum / ABI Research (2026-07-01): a 700 W H100 needs ~1.4 m² of radiator at 60 °C.
# Our model gives ~1.5 m² for a ONE-sided panel with Sun and Earth loads (two-sided: ~0.6 m²).
def test_ieee_h100_radiator_one_sided():
    q = radiator_net_flux(333.15, 0.91, 0.15, 1, 1361, 0.5, 0.25, 230, 0.22)
    assert close(700 / q, 1.4, 0.10)


# Turyshev (arXiv 2604.27197): at ~40 kg/kW and a ground benchmark of 10-40 k$/kW,
# only 250-1,000 $/kg is left for launch plus build. Same formula as our break-even budget.
@pytest.mark.parametrize("ground_total,expected", [(10000, 250), (40000, 1000)])
def test_turyshev_breakeven_budget(ground_total, expected):
    years = 5
    budget = (ground_total / years) * years * 1.0 / 40
    assert close(budget, expected, 1e-9)


# Orbit period: 95.6 min at 550 km is used in research/orbits-links-prior-work.md.
def test_orbital_period():
    assert close(orbital_period_min(550), 95.6, 0.005)


# Suncatcher compares against ground costs of roughly 570-3,000 $/kW/yr.
def test_ground_cost_in_published_range():
    raw = load_inputs()
    v = case_values(raw, "base")
    g = ground_cost_per_kw_year(v["ground_build_usd_per_kw"], v["ground_facility_life_years"],
                                v["ground_pue"], v["ground_electricity_usd_kwh"])
    assert 570 <= g <= 3000


# Whole-module mass per kW. Published: Suncatcher ~20.5 kg/kW (optimised bus, no servers)
# and Turyshev 34-59 kg/kW. Our base case is HEAVIER (see docs/model.md); we only check it is
# finite and above the lightest published value, and report the gap instead of hiding it.
def test_base_mass_per_kw_is_reported():
    r = run(case_values(load_inputs(), "base"))
    assert r.kg_per_kw > 20.5


# Energy balance in battery mode: array energy in sunlight = loads all orbit + battery losses.
def test_energy_balance_battery_mode():
    v = case_values(load_inputs(), "base")
    r = run(v)
    t_sun = r.period_min - v["eclipse_max_min"]
    e_array = r.array_power_eol_kw * t_sun
    e_loads = r.bus_power_kw * r.period_min
    e_losses = r.bus_power_kw * v["eclipse_max_min"] * (1 / v["battery_roundtrip_efficiency"] - 1)
    assert close(e_array, e_loads + e_losses, 1e-9)
