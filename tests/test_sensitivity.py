"""Phase 4 checks. The Sobol estimator is tested on the Ishigami function, a standard benchmark
with known indices (Ishigami & Homma 1990; Saltelli et al. 2008, Global Sensitivity Analysis: The Primer)."""
import numpy as np
import pytest

from eclipsa.model import case_values, load_inputs, run
from eclipsa.sensitivity import (SCENARIO_INPUTS, comonotone, monte_carlo, sobol_indices, tri_ppf,
                                 uncertain_names, win_probability)

A, B = 7.0, 0.1
V = A ** 2 / 8 + B * np.pi ** 4 / 5 + B ** 2 * np.pi ** 8 / 18 + 0.5
S1 = np.array([(0.5 * (1 + B * np.pi ** 4 / 5) ** 2) / V, (A ** 2 / 8) / V, 0.0])
ST = np.array([S1[0] + (8 * B ** 2 * np.pi ** 8 / 225) / V, S1[1], (8 * B ** 2 * np.pi ** 8 / 225) / V])


def ishigami(U):
    x = -np.pi + 2 * np.pi * U
    return np.sin(x[:, 0]) + A * np.sin(x[:, 1]) ** 2 + B * x[:, 2] ** 4 * np.sin(x[:, 0])


def test_sobol_on_ishigami():
    s1, st, _, _ = sobol_indices(ishigami, 3, n=2 ** 15, n_boot=10)
    assert np.allclose(s1, S1, atol=0.02)      # 0.314, 0.442, 0
    assert np.allclose(st, ST, atol=0.02)      # 0.558, 0.442, 0.244


def test_triangular_bounds_and_mode():
    u = np.random.default_rng(0).random(200000)
    x = tri_ppf(u, 30, 100, 200)
    assert x.min() >= 30 and x.max() <= 200
    assert abs(x.mean() - (30 + 100 + 200) / 3) < 0.5


def test_monte_carlo_reproducible_and_feasible():
    raw = load_inputs()
    a, b = monte_carlo(raw, n=500), monte_carlo(raw, n=500)
    assert np.array_equal(a["breakeven"], b["breakeven"])
    assert not np.isnan(a["breakeven"]).any()


def test_launch_price_not_an_input_of_breakeven():
    assert "launch_price_usd_kg" not in uncertain_names(load_inputs())


def test_comonotone_spans_the_all_low_all_high_bounds():
    raw = load_inputs()
    ends = comonotone(raw, u=[0.0, 1.0])     # shared draw at its ends = all pessimistic / all optimistic
    fixed = {n: raw[n]["base"] for n in SCENARIO_INPUTS}   # siting scenarios stay at base
    assert ends[0] == pytest.approx(run(case_values(raw, "low", fixed)).breakeven_launch_usd_kg)
    assert ends[1] == pytest.approx(run(case_values(raw, "high", fixed)).breakeven_launch_usd_kg)
    assert np.all(np.diff(comonotone(raw, n=201)) > 0)   # more optimistic inputs → bigger budget


def test_win_probability_falls_with_price():
    p = win_probability(np.array([50.0, 150, 250, 400]), [10, 100, 200, 300, 1000])
    assert list(p) == [1.0, 0.75, 0.5, 0.25, 0.0]
