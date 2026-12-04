<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/logo/eclipsa-stacked-white.svg">
    <img src="brand/logo/eclipsa-stacked-black.svg" alt="Eclipsa" width="360">
  </picture>
</p>

<p align="center"><b>Open simulations of data centers in orbit.</b><br>
Power, heat, mass, cost and real satellite orbits, with every number sourced.</p>

---

## What this is

Eclipsa is an open research project that asks a simple question with real physics:
**when does it make sense to run compute in orbit instead of on Earth?**

The name comes from the eclipse: the moment a satellite enters Earth's shadow and loses its
solar power. Getting that moment right is at the core of every number here.

## Roadmap

| Phase | Goal | Status |
|---|---|---|
| 1. Research | Real, sourced inputs: space solar, radiators, radiation on chips, launch cost, optical links ([research/inputs.md](research/inputs.md)) | v0 done |
| 2. Single module | Power, thermal and mass budget of one orbital compute module; cost vs a ground data center ([results](results/summary.md), [equations](docs/model.md)) | v0 done |
| 3. Constellation | Real orbits and Earth's shadow ([docs](docs/orbits.md)); real satellites from CelesTrak (SGP4), links, latency | orbits + real satellites v0 done; links next |
| 4. Sensitivity | Which assumptions decide the answer: Monte Carlo, Sobol indices, siting scenarios ([results](results/sensitivity.md), [method](docs/sensitivity.md)) | v0 done |
| 5. Publication | [Calculator at eclipsa.space](https://eclipsa.space/#calculator) (same model, parity-tested) and a [written study](docs/study.md) | calculator live; study draft v0 |

## First result (Phase 2, v0)

For a 100 kW module in a dawn-dusk orbit at 650 km (base case; several inputs are still assumptions):

- orbit breaks even with the ground only if launch **and** building the satellite together cost under about **$170 per kg**;
- the module weighs about **68 kg per kW** of compute (6.8 t), with solar array and radiators as the biggest parts;
- at today's Falcon 9 price (~$3,600/kg) launch alone costs about **21×** the non-chip cost of a ground data center (with chips included on both sides the gap is much smaller).

Our orbit simulation (checked against Cooper & Nikas, arXiv:2611.19726) shows the chosen dawn-dusk orbit
is in shadow only 3.85 % of the year, all of it around the December solstice, with eclipses up to 19.8 minutes.
Checked on real spacecraft (CelesTrak + SGP4, 3 Dec 2026): Starlink satellites spend a median 36 % of the day
in shadow, while real dawn-dusk satellites near 650 km (e.g. NASA's SPHEREx) spend 18–21 % – our model predicts 18.9 %.

See [results/summary.md](results/summary.md).

## How sure is it (Phase 4, v0)

20 000 Monte Carlo futures and Sobol indices (estimator checked on the Ishigami benchmark):

- break-even budget for launch + build: median **$166/kg**, P10–P90 **$129–210/kg** (independent inputs);
  **$67–375/kg** if all uncertainties move together;
- even at Starship's target launch price (~$200/kg, launch alone) orbit is cheaper in only **16 %** of sampled cases,
  and that leaves nothing for building the satellite;
- what decides it: **solar array mass per watt** (29 % of the variance), the **build cost** (25 %) and **life** (16 %)
  of the ground data center it competes with; then module life and radiator mass;
- where the ground data center stands matters: cheap power (0.06 $/kWh) pushes the median down to $141/kg,
  expensive power (0.20 $/kWh) up to $273/kg.

See [results/sensitivity.md](results/sensitivity.md).

<p align="center"><img src="results/sobol_indices.png" width="640" alt="Sobol indices"></p>

<p align="center"><img src="results/cost_vs_launch_price.png" width="640" alt="Cost vs launch price"></p>

## SpaceX's targets in our model

SpaceX plans satellites with **100 kW of compute per tonne** (10 kg/kW) and a Starship cost goal of about **$185/kg**.
In our model, ground AI server racks alone weigh 10–13 kg/kW and Starlink V2 mini is at least 22 kg per kW of load.
If both targets are hit, launch takes only ~16 % of the budget; at our base mass (68 kg/kW) it takes more than all of it.
See [results/starship.md](results/starship.md) and [docs/starship.md](docs/starship.md).

<p align="center"><img src="results/starship_mass.png" width="640" alt="Mass per kW vs SpaceX target"></p>

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest          # checks against published numbers (model + orbits)
.venv/bin/python -m eclipsa.report  # rebuilds results/ from data/inputs.yaml
.venv/bin/python -m eclipsa.sensitivity  # Phase 4: Monte Carlo + Sobol (~15 s)
.venv/bin/python -m eclipsa.starship     # SpaceX targets: 100 kW per tonne, $185/kg
```

## Principles

- Every input has a source. Every assumption is written down.
- Results are reproducible from this repository.
- Where data is not public, we say so and show the range.

## Links

- Web: [eclipsa.space](https://eclipsa.space)
- X: [@EclipsaSpace](https://x.com/EclipsaSpace)

## License

MIT
