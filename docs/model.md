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
  along it. Our check against the ISS shows real radiators reach only ~25 % of the ideal flux at their
  loop temperature, so this is one of the most important open questions.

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

[tests/test_benchmarks.py](../tests/test_benchmarks.py) compares the model with numbers others published:

| Check | Published | Model |
|---|---|---|
| Launch cost, Suncatcher bus 20.5 kg/kW, 5 years, at 3 600 / 200 $/kg | ~14 700 / ~810 $/kW/yr | 14 760 / 820 |
| Starcloud radiator, 20 °C, two-sided, ε 0.92, α 0.09 | 633 W/m² | ~638 (within 1 %) |
| Ideal emission per side, ε 0.91, 300 K / 350 K | 418 / 774 W/m² | same |
| ISS radiators (70 kW, 6 × 79.2 m²) | 147 W/m² | ideal at 276 K is ~598 → ISS reaches ~25 % |
| Orbit period at 550 km | 95.6 min | 95.6 |
| Ground cost vs Suncatcher's comparison range | 570–3 000 $/kW/yr | 2 321 (base) |
| Whole-module mass per kW vs Suncatcher / Turyshev | 20.5 / 34–59 kg/kW | 68 (base) – heavier, see below |

Our base module is heavier than Turyshev's 34–59 kg/kW mainly because we use a flown array
(ROSA class, 100 W/kg) instead of an optimised thin array, and we include 11 kg/kW of servers.

## 7. Known limits (to be fixed in later phases)

- Eclipse length and annual eclipse fraction are inputs, not yet computed from orbits (Phase 3).
- Radiator geometry, view factors and fin efficiency are simplified.
- No ground stations, downlink, insurance, operations, financing or satellite failures yet.
- Several inputs are marked `assumption` in data/inputs.yaml and are varied widely on purpose.

## A hand check you can do yourself

Take the base case: P_it = 100 kW, overhead 5 %, η_PMAD 0.945.

1. P_loads = 100 × 1.05 = 105 kW. P_bus = 105 / 0.945 = 111.1 kW.
2. Eclipse 19.7 min = 0.328 h → E_needed = 111.1 × 0.328 = 36.5 kWh → battery = 36.5 / 0.30 ≈ 122 kWh.
3. Radiator at 87 − 40 = 47 °C = 320 K. Two sides: 2 × 0.91 × 5.67e-8 × 320⁴ ≈ 1 082 W/m² emitted …
   now subtract 20 % fin losses, half-lit sunlight and Earth, and compare with results/summary.md (~702 W/m²).
