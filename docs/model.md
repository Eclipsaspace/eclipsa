# Eclipsa – single-module model (Phase 2)

This page lists every equation the code uses ([eclipsa/model.py](../eclipsa/model.py)).
Inputs live in one file, [data/inputs.yaml](../data/inputs.yaml), each with low / base / high values
and a source. Results are in [results/summary.md](../results/summary.md).

## Question

For one module with IT power **P_it** (base 100 kW): how heavy is it, and how much may launching and
building it cost so that it is no more expensive than the same compute on the ground?
Chips cost the same in both places, so they are left out of both sides.

## 1. Orbit

Circular orbit at altitude h:

  T = 2π · √((R_E + h)³ / μ)    with μ = 398 600.4418 km³/s², R_E = 6378.137 km

At 650 km, T ≈ 97.7 min. The longest eclipse t_e is an input (19.7 min for a dawn-dusk
sun-synchronous orbit at 650 km; Phase 3 will compute it from real orbits). Sunlit time t_s = T − t_e.

## 2. Electrical power

  P_loads = P_it · (1 + overhead)        (pumps, avionics, attitude control, communication)
  P_bus   = P_loads / η_PMAD             (power electronics losses)

**Battery mode** (compute runs through the eclipse):

  E_needed = P_bus · t_e
  E_battery (nameplate) = E_needed / DoD
  P_charge = E_needed / (η_battery · t_s)
  P_array,EOL = P_bus + P_charge

**Pause mode** (compute stops in shadow): no large battery, P_array,EOL = P_bus, and the module
computes only (1 − annual eclipse fraction) of the year.

Solar array at beginning of life and its area:

  P_array,BOL = P_array,EOL / retention_EOL
  A_array = P_array,BOL / (S · η_cell · packing)

## 3. Heat

Almost all electrical power ends as heat on the radiator:

  Q = P_bus + P_charge · (1 − η_battery)

Radiator temperature is set by the chip limit and the temperature drop through cold plates and loop:

  T_rad = T_chip,max − ΔT

Net heat rejected per m² of a panel (Stefan–Boltzmann law, deep-space sink ≈ 3 K neglected):

  q = f_fin · n_sides · ε σ T_rad⁴ − α · S · f_sun − F_earth · (ε · OLR + α · albedo · S)

  A_radiator = Q / q

- n_sides = 2 for a panel radiating from both faces.
- f_sun is the share of one face lit by the Sun (0 = edge-on, 1 = facing the Sun).
- f_fin (fin efficiency) covers the temperature drop across the panel and the coolant cooling down
  along it. It is an unsourced assumption (0.6–0.9) and one of the most important open questions.

## 4. Mass

  m_compute  = P_it · (kg per kW of servers)
  m_array    = P_array,BOL / (array W/kg)
  m_battery  = E_battery / (battery Wh/kg)
  m_radiator = A_radiator · n_sides · (kg per m² of radiating side)
  m_PMAD     = P_array,BOL / (PMAD W/kg)
  m_total    = (sum of the above) · (1 + structure fraction)

  kg/kW = m_total / P_it

## 5. Cost per kW of compute per year

Launch only, spread over the module's life L:

  C_orbit = (kg/kW) · (launch $/kg) / L / availability

Ground data center (building amortised over its own life, plus electricity):

  C_ground = (build $/kW) / L_facility + PUE · 8760 h · (electricity $/kWh)

**Break-even budget**: the money per kg that is left for launch **and** building the satellite
before the orbit becomes more expensive than the ground:

  B = C_ground · L · availability / (kg/kW)

We report B instead of inventing a satellite build cost: there is no reliable public number for it.
If launch alone costs more than B, orbit cannot win no matter how cheap the satellite is.

## 6. How we check the model

[tests/test_benchmarks.py](../tests/test_benchmarks.py) has two kinds of checks.

**Against numbers others published:**

| Check | Published | Model |
|---|---|---|
| Launch cost, Suncatcher bus 20.5 kg/kW, 5 years, at 3 600 / 200 $/kg | ~14 700 / ~810 $/kW/yr | 14 760 / 820 |
| Starcloud radiator, 20 °C, two-sided, ε 0.92, α 0.09 | 633 W/m² | ~638 (within 1 %) |
| IEEE Spectrum: radiator for a 700 W H100 at 60 °C | ~1.4 m² | 1.49 m² one-sided (0.63 m² two-sided) |
| Turyshev: budget at 40 kg/kW and a 10–40 k$/kW ground benchmark | 250–1 000 $/kg | 250–1 000 $/kg |

**Consistency checks:** ideal emission per side (418 / 774 W/m² at 300 / 350 K), orbit period
(95.6 min at 550 km), ISS radiators below ideal emission, base ground cost inside Suncatcher's
570–3 000 $/kW/yr comparison range, and energy balance over one orbit.

**A known gap we report, not hide:** our base module is **68 kg/kW**, heavier than published
estimates (Suncatcher ~20.5 kg/kW for an optimised bus without servers; Turyshev 34–59 kg/kW).
The main reasons: we use a flown roll-out array (100 W/kg) rather than an optimised thin array,
we include 11 kg/kW of servers, and 5 kg/m² radiators. Closing this gap is Phase 2 v1 work.

## 7. Known limits (to be fixed in later phases)

- Eclipse length and annual eclipse fraction are inputs, not yet computed from orbits (Phase 3).
- Radiator geometry, view factors and fin efficiency are simplified.
- No ground stations, downlink, insurance, operations, financing or satellite failures yet.
- Solar cell temperature derating is not modelled yet (about −0.28 %/°C for triple-junction cells, research/power-thermal.md §2a).
- Several inputs are marked `assumption` in data/inputs.yaml and are varied widely on purpose.

## A hand check you can do yourself

Take the base case: P_it = 100 kW, overhead 5 %, η_PMAD 0.945.

1. P_loads = 100 × 1.05 = 105 kW. P_bus = 105 / 0.945 = 111.1 kW.
2. Eclipse 19.7 min = 0.328 h → E_needed = 111.1 × 0.328 = 36.5 kWh → battery = 36.5 / 0.30 ≈ 122 kWh.
3. Radiator at 87 − 40 = 47 °C = 320 K. Two sides: 2 × 0.91 × 5.67e-8 × 320⁴ ≈ 1 084 W/m² emitted.
4. Fin losses: × 0.8 → 867 W/m². Sunlight on half a face: 0.15 × 1361 × 0.5 ≈ 102 W/m².
   Earth: 0.25 × (0.91 × 230 + 0.15 × 0.22 × 1361) ≈ 64 W/m². Net: 867 − 102 − 64 ≈ 702 W/m².
5. Heat ≈ 111.1 kW + battery losses ≈ 114.2 kW → radiator ≈ 114 200 / 702 ≈ 163 m². Compare with results/summary.md.
