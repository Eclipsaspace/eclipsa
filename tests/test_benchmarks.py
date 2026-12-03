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


# ISS ATCS overview: 70 kW over 6 HRS radiators of 79.2 m² planform at ~2.8 °C ammonia.
# Flux ≈ 147 W/m² planform. Our ideal two-sided emission at 276 K (~598 W/m²) must be ABOVE that.
# Finding: the real ISS radiator reaches only ~25 % of ideal (environment loads, colder outlet,
# fin losses). This is why the model has a radiator_fin_efficiency parameter and why the
# base value is treated as optimistic until a real radiator design is modelled.
def test_iss_radiator_flux_is_below_ideal():
    ideal = radiator_net_flux(276, 0.91, 0.0, 2, 0.0, 0.0, 0.0, 0.0, 0.0)
    assert ideal > 147
    assert 0.2 < 147 / ideal < 0.3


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


# Whole-module mass per kW must sit in the published band:
# Suncatcher ~20.5 kg/kW (optimised Starlink bus) … Turyshev 34-59 kg/kW (with fixed mass).
def test_base_mass_per_kw_in_published_band():
    r = run(case_values(load_inputs(), "base"))
    assert 15 <= r.kg_per_kw <= 70


# Energy balance in battery mode: array energy in sunlight = loads all orbit + battery losses.
def test_energy_balance_battery_mode():
    v = case_values(load_inputs(), "base")
    r = run(v)
    t_sun = r.period_min - v["eclipse_max_min"]
    e_array = r.array_power_eol_kw * t_sun
    e_loads = r.bus_power_kw * r.period_min
    e_losses = r.bus_power_kw * v["eclipse_max_min"] * (1 / v["battery_roundtrip_efficiency"] - 1)
    assert close(e_array, e_loads + e_losses, 1e-9)
