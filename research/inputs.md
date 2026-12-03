# Eclipsa – model inputs v0 (Phase 1)

Status: 2026-12-03. These are the starting values for the Phase 2 single-module model.
Every value comes from the three detailed research files, where each number has its source,
date and confidence:

- [power-thermal.md](power-thermal.md) – sunlight, solar cells and arrays, batteries, radiators, power electronics
- [chips-launch-ground.md](chips-launch-ground.md) – radiation, compute hardware, launch prices, ground data center baseline
- [orbits-links-prior-work.md](orbits-links-prior-work.md) – eclipses, orbit data and tools, laser and radio links, prior projects

The model will always run **low / base / high** so that no single assumption decides the answer.

## Baseline values

| Input | Low | Base | High | Unit | Detail file |
|---|---|---|---|---|---|
| Solar constant | 1321.6 (aphelion) | 1361 | 1412.9 (perihelion) | W/m² | power-thermal |
| Solar cell efficiency (triple-junction, BOL → EOL) | 26.1 | 29.3 | 29.3 | % | power-thermal |
| Solar array specific power | 30 (typical flown) | 100 (ROSA class) | 200 (best flown) | W/kg | power-thermal |
| Battery pack specific energy | 75 | 150 | 250 | Wh/kg | power-thermal |
| Battery depth of discharge in LEO | 20 | 25 | 30 | % | power-thermal |
| Radiator emissivity | – | 0.91 | – | – | power-thermal |
| Radiator temperature | 300 | 320 | 350 | K | power-thermal |
| Radiator areal mass | 7 (ISS) | 5 | 4.5 (NASA target) | kg/m² | power-thermal |
| GPU max temperature (H100 PCIe) | – | 87 | – | °C | power-thermal |
| Accelerator efficiency (H100 → GB200) | 1.4 | 1.5 | 1.5 | TFLOPS/W (BF16 dense) | chips-launch-ground |
| Server mass per kW (ground) | 13 | 11 | 10 | kg/kW | chips-launch-ground |
| Whole satellite mass per kW | 59 (Turyshev) | 34 | 20 (Suncatcher ref.) | kg/kW | chips + orbits |
| Hardware lifetime | 5 | 5 | 6 | years | chips-launch-ground |
| Radiation dose, SSO ~500–650 km, 3–10 mm Al | 630 | 150 | 130 | rad/yr | chips-launch-ground |
| Launch price to LEO | 4200 (F9 reusable) | 3600 (F9, Suncatcher) | 200 (Starship 2035 proj.) | $/kg | chips-launch-ground |
| Ground DC build cost (no chips) | 23.3 | 17.6 | 8.9 | M$/MW | chips-launch-ground |
| Ground electricity price | 0.19 €/kWh (EU) | 0.0862 $/kWh (US ind.) | – | per kWh | chips-launch-ground |
| Ground PUE | 1.54 | 1.52 | 1.09 | – | chips-launch-ground |
| Longest eclipse per orbit, normal LEO | – | 35–36 | – | min | orbits |
| Longest eclipse, dawn-dusk SSO 550 / 650 km | – | 21.7 / 19.7 | – | min | orbits |
| Eclipse days per year, dawn-dusk SSO 550 km | – | ~97 | – | days | orbits |
| Altitude for eclipse-free dawn-dusk SSO | – | ~1400 | – | km | orbits |
| Laser link between satellites (today) | 2.5 (SDA) | 100 (Starlink) | 1600 (Suncatcher lab, 100–200 m) | Gbps | orbits |
| Optical downlink to ground (demo) | – | 200 | – | Gbps | orbits |

"Low" means the side that is worse for orbit, "high" the side that is better for orbit.

## What Phase 1 already tells us

1. **Cost is the main question, not physics.** Independent estimates put orbit at about 3× the
   cost of a ground data center today (IEEE Spectrum, 1 GW over 5 years). Break-even needs launch
   at roughly $100–250 per kg, i.e. Starship at full reuse.
2. **The shadow matters even in the "always sunny" orbit.** A dawn-dusk sun-synchronous orbit at
   550–650 km still has about three months a year with eclipses up to ~20 minutes. That means
   batteries or a pause in compute. This is exactly what Eclipsa is named after.
3. **Radiation looks manageable** in sun-synchronous orbit: Google's TPU survived 15 krad without
   hard failure, far more than ~0.75 krad in 5 years. Memory errors are the weak point.
4. **Heat is the hardest engineering part.** Radiators reject ~400–800 W/m² per side, so a 100 kW
   module needs on the order of 100+ m² of radiator. Google's Suncatcher paper gives no thermal
   numbers at all, which is a gap we can fill.

## Open gaps to close before Phase 2

- Dose vs shielding curve (plan: run ESA SPENVIS ourselves).
- Radiator mass and chip-to-radiator temperature drop at 100 kW scale.
- Power electronics mass at 100 kW+ (data only up to 5 kW).
- Drag lifetime at 550, 650 and 1000 km (plan: compute with Orekit or a drag model).
- Primary sources for SpaceX orbital-compute claims (FCC filings).
- Laser terminal mass and power from vendor datasheets.

The full gap lists are at the end of each detail file.
