# Phase 4 – sensitivity: method

Code: [eclipsa/sensitivity.py](../eclipsa/sensitivity.py) · Results: [results/sensitivity.md](../results/sensitivity.md) ·
Tests: [tests/test_sensitivity.py](../tests/test_sensitivity.py)

## The question

The model (Phase 2) turns its inputs into one number, the **break-even budget** *B*: how many dollars per kg
launch and satellite build may cost together so that one 100 kW module in orbit costs the same per kW-year
as a data center on the ground (chips left out on both sides):

    B = C_ground · L · availability / (kg per kW)

Launch price is therefore not an input of *B*: it is what *B* is compared with. "Launch price decides it" (Phase 2)
and "these inputs decide it" (here) are two halves of one statement: the inputs set the threshold *B*, and the
launch price decides on which side of it we are.

## Three choices we made, and why

1. **Triangular distributions.** Each input with a range gets a triangle from its pessimistic to its optimistic
   value in [data/inputs.yaml](../data/inputs.yaml), most likely at the base value. We have three numbers per input,
   not a measured distribution, and the triangle uses exactly those three. This is an assumption.
2. **Independent draws.** Inputs are drawn independently. Real errors may be linked (if space hardware stays heavy,
   it may stay heavy everywhere), so we also run the opposite extreme: one shared draw moves every input from
   pessimistic to optimistic together ("comonotone"). The two results bracket the plausible spread; neither is a
   hard bound.
3. **Choices are scenarios, not uncertainty.** Orbit (Phase 2) and the power price of the ground data center are
   decisions about *where*, not unknowns. Power price runs as three scenarios: 0.06, 0.086 (US industrial average)
   and 0.20 $/kWh. Mixing it into the random draws made it look like the top uncertainty, only because its range
   (0.06 … 0.086 … 0.20) is lopsided: 81 % of draws landed above the base value.

## Methods

**Monte Carlo.** 20 000 draws of all 26 uncertain inputs at once, fixed seed (2026). Reported: P10, median, P90.

**Sobol indices.** The share of the variance of *B* caused by each input.
- First order *S*ᵢ (input alone): Saltelli et al. 2010 estimator, outputs centred to cut noise.
- Total *S*ₜᵢ (with all interactions): Jansen 1999 estimator.
- Matrices A, B and ABᵢ of 2¹⁶ rows each, so 2¹⁶ · 28 ≈ 1.8 million model runs (about 10 s; one run takes ~3 µs).
- 95 % intervals by bootstrap (200 resamples). Where *S*ᵢ and *S*ₜᵢ intervals overlap we claim no interaction.
- **Check:** on the Ishigami function, whose indices are known exactly (S = 0.314, 0.442, 0; Sₜ = 0.558, 0.442, 0.244),
  our estimator agrees within 0.02 ([test](../tests/test_sensitivity.py)).

**Spearman rank correlation** in the Monte Carlo sample as an independent cross-check of the ranking and its sign.

**Win probability.** For each price *P* ($/kg, launch + build): the share of Monte Carlo cases with *B* ≥ *P*.
This is a share of sampled cases under the assumptions above, not a forecast.

**Map.** *B* over a grid of the two inputs with the largest total effect, all others at base.

## What it does not cover (yet)

- Satellite build cost is not modelled separately; the budget *B* has to cover it together with launch.
- Inputs with no range (orbit, chip temperature, eclipse length) are fixed by design; see Phase 2 and 3.
- Model-form uncertainty: solar cell efficiency and packing factor show zero effect because array mass is
  computed per watt (W/kg), not per m². A per-area mass model would give them weight.
- No correlation structure between inputs beyond the two extremes.
