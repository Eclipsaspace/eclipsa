# Eclipsa – model inputs v0 (Phase 1)

Status: 2026-12-03. These are the starting values for the Phase 2 single-module model.
Every value comes from the three detailed research files, where each number has its source,
date and confidence:

- [power-thermal.md](power-thermal.md) – sunlight, solar cells and arrays, batteries, radiators, power electronics
- [chips-launch-ground.md](chips-launch-ground.md) – radiation, compute hardware, launch prices, ground data center baseline
- [orbits-links-prior-work.md](orbits-links-prior-work.md) – eclipses, orbit data and tools, laser and radio links, prior projects

The model always runs **low / base / high** so that no single assumption decides the answer.

## Baseline values

The values the model uses now live in one file: **[data/inputs.yaml](../data/inputs.yaml)**.
The full table (with sources) is generated into [results/summary.md](../results/summary.md), so the
code and the published table cannot drift apart. Convention: **low = worse for orbit** on every row,
including ground rows (low = a cheap ground data center).

## What Phase 1 tells us (corrected 2026-12-03)

1. **Cost is the main question, not physics.** An independent model (IEEE Spectrum, 1 GW over
   5 years) finds orbit about 3× the ground cost **in its best case**. Turyshev (arXiv 2604.27197)
   finds that only about $250–1,000 per kg is left for launch **plus satellite build** at cost parity,
   far below today's Falcon 9 price.
2. **The shadow matters even in the "always sunny" orbit.** A dawn-dusk sun-synchronous orbit at
   550–650 km still has about three months a year with eclipses up to ~20 minutes. That means
   batteries or a pause in compute. This is exactly what Eclipsa is named after.
3. **Radiation looks manageable** in sun-synchronous orbit: Google's TPU survived 15 krad without
   hard failure, far more than ~0.75 krad in 5 years. Memory errors are the weak point.
4. **Heat is the hardest engineering part.** Published figures imply roughly **200–250 m² of
   radiator per 100 kW** (Turyshev: ~2,500 m² per MW; IEEE Spectrum: ~80 m² per 40 kW rack).
   Google's Suncatcher paper gives no thermal numbers at all, which is a gap we can fill.

## Open gaps to close before Phase 2

- Dose vs shielding curve (plan: run ESA SPENVIS ourselves).
- Radiator mass and chip-to-radiator temperature drop at 100 kW scale.
- Power electronics mass at 100 kW+ (data only up to 5 kW).
- Drag lifetime at 550, 650 and 1000 km (plan: compute with Orekit or a drag model).
- Primary sources for SpaceX orbital-compute claims (FCC filings).
- Laser terminal mass and power from vendor datasheets.

The full gap lists are at the end of each detail file.
