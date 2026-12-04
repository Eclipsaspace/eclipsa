"""Checks for the SpaceX-target analysis (eclipsa/starship.py)."""
import numpy as np
import pytest

from eclipsa.model import load_inputs
from eclipsa.starship import (SPACEX_KG_PER_KW, STARSHIP_TARGET_USD_KG, budget, designs,
                              ground_cost_samples, scale_needed, v2mini_kg_per_kw_load)


def test_spacex_numbers():
    assert SPACEX_KG_PER_KW == 10.0                      # 100 kW per tonne
    assert STARSHIP_TARGET_USD_KG == pytest.approx(185)  # 99 % below $18 500/kg


def test_best_design_is_lighter_than_base_but_above_target():
    base, best = designs(load_inputs())
    assert SPACEX_KG_PER_KW < best.kg_per_kw < base.kg_per_kw
    assert best.battery_kwh == 0                          # no eclipse at 1 400 km dawn-dusk
    assert scale_needed(best) == pytest.approx(best.kg_per_kw / 10)


def test_budget_scales_inversely_with_mass():
    g, life = ground_cost_samples(load_inputs(), n=1000)
    assert np.allclose(budget(g, life, 10) / budget(g, life, 20), 2.0)


def test_budget_matches_model_breakeven_at_base():
    raw = load_inputs()
    base, _ = designs(raw)
    g = np.array([base.ground_usd_kw_yr]); life = np.array([raw["lifetime_years"]["base"]])
    assert budget(g, life, base.kg_per_kw)[0] == pytest.approx(base.breakeven_launch_usd_kg)


def test_v2mini_conversion_is_a_lower_bound_above_array_basis():
    _, best = designs(load_inputs())
    v2 = v2mini_kg_per_kw_load(best)
    assert 575 / 28 < v2 < 575 / 28 * 1.2
