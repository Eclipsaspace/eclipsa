# Eclipsa – real orbits and Earth's shadow (Phase 3)

Code: [eclipsa/orbits.py](../eclipsa/orbits.py). Checks: [tests/test_orbits.py](../tests/test_orbits.py).

## What it does

1. **Sun.** Position of the Sun for any moment, from the low-precision formula of the
   Astronomical Almanac (about 0.01° accurate): mean longitude L, mean anomaly g,
   ecliptic longitude λ = L + 1.915° sin g + 0.020° sin 2g, obliquity ε, distance
   R = 1.00014 − 0.01671 cos g − 0.00014 cos 2g AU.
2. **Sun-synchronous orbit.** Earth's bulge (J2) turns an orbit's plane. At the right inclination the
   plane turns 360° per year, so it keeps the same angle to the Sun:

     cos i = −(2π / 1 year) / (1.5 · n · J2 · (R_E / a)²)

   The plane starts with its ascending node at 06:00 local time (the dawn-dusk plane).
3. **Shadow.** A satellite is in shadow when it is behind Earth (r · ŝ < 0) and closer than one Earth
   radius to the Sun–Earth line (cylindrical model, as in Cooper & Nikas). A conical model with the
   Sun's real size is also available; it gives eclipses about 0.5 min shorter.
4. **One year in 10-second steps** (3.15 million positions). From this we get every eclipse pass,
   the longest one, the number of days with any eclipse and the total hours of shadow.

## Check against the published study

Cooper & Nikas, "Eclipse-minimising sun-synchronous orbits in a mean-Sun rotating frame",
arXiv:2611.19726, Table 2 (06:00 dawn-dusk plane):

| Altitude | Longest eclipse – paper / ours | Days with eclipse – paper / ours | Hours per year – paper / ours |
|---|---|---|---|
| 550 km | 21.7 / 21.7 min | 97 / 98 | 424 / 424 |
| 800 km | 16.9 / 17.0 min | 74 / 74 | 234 / 234 |
| 1000 km | 13.0 / 13.2 min | 56 / 56 | 130 / 130 |
| 1200 km | 8.7 / 8.7 min | 36 / 37 | 54 / 53 |
| 1400 km | eclipse-free | 0 | 0 |

The paper uses a mean Sun; we use the real Sun of 2026, so small differences are expected.

## What it tells us for Eclipsa (650 km)

- Longest eclipse **19.8 min** (conical shadow: 19.3 min).
- **88 days** a year with eclipses, all around the December solstice; the other ~9 months have none.
- **337 hours** of shadow per year = **3.85 %** of the time.
- The mirror plane (18:00 node) has the same numbers but its season in June.

These values now feed the module model (data/inputs.yaml: `eclipse_max_min`, `eclipse_annual_fraction`).

## Real satellites

`python -m eclipsa.real_sats` loads CelesTrak orbit data (OMM JSON, cached for 2 hours because
CelesTrak refuses more frequent downloads), propagates every satellite for one day with SGP4 and
applies the same shadow test. Results: [results/real_satellites.md](../results/real_satellites.md).

First run, 3 December 2026 (11 177 Starlink and 16 924 active satellites downloaded):

- **Starlink** (9 925 satellites above 400 km): median **36 %** of the day in shadow.
- **Dawn-dusk satellites with a 06:00 node** (119): median 21.9 %, because early December is their
  eclipse season. Those at 620–680 km (18 satellites, e.g. NASA's SPHEREx and PUNCH) spend
  **17.8–20.8 %** in shadow; our model of a 650 km 06:00 orbit predicts **18.9 %** for the same day.
- **Dawn-dusk satellites with an 18:00 node** (201): median **0 %**; they are outside their season.

This is an independent check of the orbit model on real spacecraft, and it shows why Eclipsa picks a
dawn-dusk orbit: about 4 % shadow per year instead of about 36 % for a Starlink-type orbit.

## Limits

- Circular orbits only; no drag, no station-keeping, no Moon shadow.
- No penumbra in the default model (cylindrical umbra, same as the paper).
- SGP4 on Starlink data drifts ~1 km after 6 h and ~38 km after 7 days (arXiv:2605.19850),
  so real-satellite runs must use fresh data.
