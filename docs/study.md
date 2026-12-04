# When does compute belong in orbit?

**An open, sourced model of orbital data centers, checked against published work and real satellites**

**Samuel Sabovčík** · Eclipsa project · draft v0 · 3 December 2026 · [eclipsa.space](https://eclipsa.space) ·
code and data: [github.com/Eclipsaspace/eclipsa](https://github.com/Eclipsaspace/eclipsa)

---

## Abstract

Several companies now plan to put AI data centers in orbit, where sunlight is almost constant and there is no grid
to wait for. We ask a narrow question: for one 100 kW compute module, **how cheap must launch and satellite build
become before orbit costs the same per kW-year as a data center on the ground?** We build an open model of power,
batteries, radiators, mass and cost with 34 inputs, each with a pessimistic, base and optimistic value and a source
or an explicit "assumption" label. Orbit geometry comes from a one-year simulation with a real Sun, which matches a
published reference within 0.2 minutes of eclipse length. Real satellites propagated with SGP4 confirm the model:
dawn-dusk spacecraft near 650 km spend 18–21 % of the day in shadow on 3 December 2026; the model predicts 18.9 %.
In the base case the module weighs **68 kg per kW** of compute, and orbit breaks even only if launch **plus** build
cost below **$171 per kg**. Over 20 000 Monte Carlo futures the threshold is **$129–210/kg** (P10–P90), or $67–375/kg
if all uncertainties move together. Today's launch price alone is about $3 600/kg. Sobol indices show that the
answer is decided by solar-array power per kg (29 % of the variance) and by the cost and life of the ground data
center it competes with (25 % and 16 %). The radiator inputs together explain 12 % of the uncertainty, although
radiators are a quarter of the module mass. Every number in this paper can
be reproduced with one command, and readers can change any assumption in a calculator at eclipsa.space.

## 1. Introduction

Ground data centers are limited by power: grid connections for large sites now take years [LBNL Queued Up 2025;
Ember 2025]. In orbit, a solar array in a dawn-dusk sun-synchronous orbit sees the Sun for all but a few weeks
a year. Google's Project Suncatcher [Google Research, arXiv:2511.19468], Starcloud's first H100 in orbit
[Starcloud white paper; NVIDIA 2025] and SpaceX filings for very large constellations have turned the idea
into a plan.

Published estimates disagree by more than an order of magnitude. Starcloud projects launch at ~$30/kg and large
savings [Starcloud]. An independent 1 GW comparison finds orbit about 3× the ground cost in its best case
[IEEE Spectrum, McCalip model]. Turyshev finds that only about $250–1 000/kg is left for launch plus build at
parity [arXiv:2604.27197]. These studies use different inputs and rarely publish all of them.

Our contribution is not a new design but a **transparent yardstick**:

1. one open model whose every input has a range and a source, in one file (`data/inputs.yaml`);
2. orbit geometry from simulation, validated against a published table and against real spacecraft;
3. a global sensitivity analysis that says which inputs decide the answer;
4. an interactive calculator running the same model, so others can test their own assumptions.

## 2. Model of one module

Full equations: [docs/model.md](model.md). Summary:

- **Load.** 100 kW of IT power (chips and servers), plus 5 % for pumps, avionics and communication, divided by
  power-electronics efficiency (94.5 %, Airbus PPU datasheet).
- **Eclipse.** In *battery mode* the batteries carry the full bus through the longest eclipse; in *pause mode*
  compute stops in shadow and availability drops by the annual shadow fraction.
- **Solar array.** Sized for end-of-life power (85 % of beginning-of-life) plus battery recharge; mass from
  array specific power (base 100 W/kg, ROSA class; range 30–200 W/kg).
- **Radiators.** Net flux per m² from the Stefan–Boltzmann law minus absorbed sunlight, Earth infrared and albedo,
  with a fin efficiency; radiator temperature = chip limit (87 °C) minus a 40 K drop.
- **Mass.** Compute + array + batteries + radiators + power electronics, plus 15 % structure and margin.
- **Cost.** Chips cost the same in orbit and on the ground, so they are left out on both sides. The ground side
  is building cost over its life ($17.6 M/MW over 15 years; Cushman & Wakefield 2026) plus electricity
  (PUE 1.52, Uptime Institute 2026; 8.62 ¢/kWh, US EIA 2025).
- **Break-even budget.** B = C_ground · L · availability / (kg per kW), the $/kg that launch and satellite build
  may cost together. Launch price is compared with B; it is not an input of it.

**Checks.** The building blocks reproduce published numbers: Starcloud's ~838 W/m² two-sided plate, the IEEE
Spectrum ~1.4 m² one-sided radiator for an H100, an ISS radiator flux below the ideal limit, Suncatcher's
launched-power price and Turyshev's break-even budget (tests in `tests/test_benchmarks.py`).

## 3. Orbits and the shadow

Full method: [docs/orbits.md](orbits.md). We step a full year (10 s steps) with the Astronomical Almanac
low-precision Sun, a cylindrical and a conical umbra, and the J2 sun-synchronous inclination.

| Dawn-dusk SSO | Longest eclipse, ours / Cooper & Nikas | Eclipse days | Hours per year |
|---|---|---|---|
| 550 km | 21.7 / 21.7 min | 98 / 97 | 424 / 424 |
| 650 km (chosen) | 19.8 min | 88 | 337 (3.85 % of the year) |
| 1 400 km | 0 | 0 | 0 |

Our 06:00-node orbit has its whole eclipse season around the December solstice; the mirror 18:00 orbit has it in
June. Reference: Cooper & Nikas, arXiv:2611.19726, Table 2.

**Real satellites.** We propagated 10 245 CelesTrak element sets with SGP4 for 3 December 2026. Starlink
satellites spend a median 36 % of the day in Earth's shadow. Real dawn-dusk spacecraft near 650 km with a 06:00
node, such as NASA's SPHEREx and PUNCH, spend 17.8–20.8 %; our model gives 18.9 % for the same day
([results/real_satellites.md](../results/real_satellites.md)). The orbit choice cuts the battery from 220 kWh
(normal LEO, worst case) to 122 kWh and raises the break-even budget by about 24 %.

## 4. Results, base case

| | Pessimistic | Base | Optimistic |
|---|---|---|---|
| Solar array area | 841 m² | 467 m² | 334 m² |
| Battery | 198 kWh | 122 kWh | 70 kWh |
| Radiator panel area | 707 m² | 163 m² | 93 m² |
| Module mass | 27.7 t | 6.8 t | 3.2 t |
| Mass per kW of compute | 277 kg | 68 kg | 32 kg |
| Break-even launch + build | $18/kg | $171/kg | $946/kg |

All-pessimistic and all-optimistic are corner cases, not likely outcomes. At today's ~$3 600/kg, launch alone
costs about 21× what the ground data center costs per kW-year without chips. Our base mass, 68 kg/kW, is heavier
than published designs (Suncatcher-derived ~20 kg/kW for the bus; Turyshev 34–59 kg/kW). No single input explains
the gap: the mass is spread over array (25 %), radiators (24 %), compute (16 %), structure (13 %), batteries (12 %)
and power electronics (10 %). Even with the best sourced values for array, structure, radiator and battery at
once, the model gives 47 kg/kW. Published designs likely use lighter power electronics, smaller batteries or
leave parts out; finding which is the next step (Section 7).

## 5. Sensitivity

Method: [docs/sensitivity.md](sensitivity.md). Each uncertain input gets a triangular distribution (pessimistic,
base, optimistic); 26 inputs are drawn independently. Ground electricity price is a siting choice, so it runs as
scenarios instead. Sobol indices use the Saltelli (first-order) and Jansen (total) estimators with 2¹⁶ samples;
the estimator reproduces the known indices of the Ishigami test function within 0.02.

| Break-even budget ($/kg) | P10 | Median | P90 |
|---|---|---|---|
| Independent inputs (US power, 0.086 $/kWh) | 129 | 166 | 210 |
| All inputs linked | 67 | 173 | 375 |
| Ground site with cheap power, 0.06 $/kWh | 108 | 141 | 182 |
| Ground site with expensive power, 0.20 $/kWh | 217 | 273 | 335 |

| Input | Total Sobol index |
|---|---|
| Solar array power per kg | 0.29 |
| Ground data center build cost per kW | 0.25 |
| Ground building life | 0.16 |
| Module life | 0.06 |
| Radiator mass per m² | 0.05 |
| all other 21 inputs together | 0.21 |

At Starship's target of ~$200/kg (launch alone) orbit is cheaper in only 16 % of sampled cases, and that leaves no
budget for building the satellite. Solar cell efficiency shows no effect, because array mass is modelled per watt;
this is a limit of the model, not a finding.

## 6. Discussion

**Cost, not physics, decides.** Every case is physically buildable; none of the 20 000 draws produced a radiator
that could not reject the heat. The question is only price per kg.

**Radiators are heavy but well understood.** They are 24 % of the base module mass, as much as the solar array.
But their nine inputs together explain only 12 % of the uncertainty in the answer, because the physics is simple
and the ranges are narrow: a two-sided deployed panel at ~320 K rejects ~700 W/m² net in our base case. Solar-array
power per kg alone explains 29 %. A Sobol index measures how much an input's *uncertainty* moves the answer,
not how big that part is.

**The ground side is half the answer.** Two of the three strongest inputs describe the ground data center. A
comparison against a cheap-power site and one against an expensive-power site differ by a factor of two. Claims
about orbital compute should say which ground data center they compare with.

**Limits.** Satellite build cost is not separated from launch. Radiation effects on chips, drag, debris,
inter-satellite links, latency and ground stations are not yet in the cost. Inputs are treated as independent or
fully linked, nothing in between. Nine of the 34 inputs are labelled as our own assumptions (two of them are
design choices: module size and two-sided radiators); the most influential is the ground building life
(16 % of the variance).

## 7. Conclusion and next steps

For one 100 kW module in a dawn-dusk orbit at 650 km, orbit matches a ground data center only if launch and build
together fall to roughly **$130–210 per kg**, about 20× below today's launch price alone. The answer depends most
on how light solar arrays become and on which ground data center is the comparison.

Next: (1) a mass model per m² and per W for arrays to close the gap to published designs; (2) satellite build cost
as its own input; (3) optical links and latency for a constellation; (4) radiation dose with ESA SPENVIS.

## Reproduce

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest              # 33 checks against published numbers and the JS calculator
.venv/bin/python -m eclipsa.report      # Phase 2 tables and charts
.venv/bin/python -m eclipsa.real_sats   # real satellites (CelesTrak, SGP4)
.venv/bin/python -m eclipsa.sensitivity # Monte Carlo + Sobol
```

## References

Full source tables with dates and confidence: [research/](../research/).

- Cooper & Nikas. *Eclipse-minimising sun-synchronous orbits in a mean-Sun rotating frame.* arXiv:2611.19726 (2026).
- Google Research. *Towards a future space-based, highly scalable AI infrastructure system design* (Project Suncatcher). arXiv:2511.19468 (2025).
- Turyshev. *Orbital Data Centers: Spacecraft Constraints and Economic Viability.* arXiv:2604.27197 (2026).
- Li et al. *AI Infrastructure in Space: How Far Can We Go?* arXiv:2608.21034 (2026).
- Jankovic. *How long can you trust a Starlink TLE?* arXiv:2605.19850 (2026).
- Starcloud (Lumen Orbit). *Why we should train AI in space.* White paper v1.03 (2024), starcloudinc.github.io/wp.pdf.
- IEEE Spectrum. Independent 1 GW orbital vs terrestrial comparison (McCalip model), 2025–2026.
- Cushman & Wakefield. *Data Center Development Cost Guide 2026.*
- Uptime Institute. *Global Data Center Survey* 2025 and 2026.
- U.S. EIA. *Electric Power Monthly*, Table 5.3 (2025 average industrial price).
- Airbus. *ELEKTRO PPU NG1 datasheet* (2024).
- NASA GSFC. *TSIS-1 total solar irradiance.*
- Ishigami & Homma (1990); Saltelli et al. (2010), *Computer Physics Communications* 181; Jansen (1999),
  *Computer Physics Communications* 117 — sensitivity estimators.
- Vallado, Crawford, Hujsak & Kelso. *Revisiting Spacetrack Report #3.* AIAA 2006-6753; CelesTrak GP data; python-sgp4; satellite.js.
