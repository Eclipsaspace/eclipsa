# SpaceX's targets in our model – method and sources

Code: [eclipsa/starship.py](../eclipsa/starship.py) · Results: [results/starship.md](../results/starship.md) ·
Tests: [tests/test_starship.py](../tests/test_starship.py)

## SpaceX's public numbers

| Number | Value used | Source | Status |
|---|---|---|---|
| Compute per tonne of satellite | 100 kW/t → 10 kg/kW | SpaceX FCC application SAT-LOA-20260108-00016 (up to 1 million satellites), as reported by [Via Satellite, 2 Feb 2026](https://www.satellitetoday.com/connectivity/2026/02/02/spacex-acquires-xai-to-pursue-orbital-data-center-constellation/): launching 1 million tonnes a year of satellites "would be able to generate 100 kW of compute power per tonne", 100 GW a year | as reported; the filing itself not read |
| Launch cost goal | "reduce the cost to reach orbit by 99% or more relative to the historical average launch cost" | [SpaceX EU prospectus](https://content.spacex.com/cms-assets/FINAL_Documents%20and%20Updates/SpaceX%20-%20EU%20Prospectus%20(Approved%20by%20Bafin)%20-%20June%205,%202026.pdf) (BaFin-approved, 5 June 2026), PDF p. 71; press reports the same text in the S-1 (SEC, 20 May 2026) | primary (EU prospectus), read |
| Historical average launch cost | $18,500/kg (citing NASA) | same prospectus, PDF p. 71 | primary, read |
| → Starship target | ≤ $185/kg | 1 % of $18,500 | derived |
| Starship V3 payload | 100 t, fully reusable | same prospectus, PDF p. 72 | primary, read |
| Orbital compute needs full reuse | "AI compute satellites at scale need full Starship reusability to be economically compelling" | same prospectus, risk factors | primary, read |
| Starlink V2 mini | 575 kg, ~28 kW of solar array → 20.5 kg per kW of array; ≥ 22.5 kg per kW of load | Google's estimate in the Suncatcher paper, arXiv:2511.19468 (SpaceX does not publish it) | estimate |
| FCC authorization | up to 1 million satellites, granted in part 25 Nov 2026 | [CNBC](https://www.cnbc.com/2026/11/25/spacex-fcc-satellite-approval.html), [Via Satellite](https://www.satellitetoday.com/connectivity/2026/11/25/fcc-approves-spacexs-1-million-satellite-orbital-data-center-constellation/) | press |

We read "per tonne" as per tonne of the whole satellite, because it is used to turn tonnes launched into GW.

## Method

1. **Mass.** Two designs from our model: the base case (650 km dawn-dusk, batteries) and the lightest design our
   input ranges allow (every input at its optimistic value, 1 400 km dawn-dusk orbit with no eclipse, so no battery;
   several optimistic values are our own assumptions). Plus Starlink V2 mini as the lightest flown SpaceX reference,
   converted from kW of array to kW of load with the array-to-load ratio of the eclipse-free design (a lower bound).
2. **Money, per kW of compute.** One kW of ground compute over the module life L costs G · L (G = build cost share,
   PUE and power, drawn as in Phase 4, US average power price). This budget does not depend on satellite mass.
   Launch takes $185/kg × kg/kW of it; what remains is left to build and run the satellite. (Per kg, the
   break-even is G · L / (kg/kW), the curve in the chart.)

## Limits

- Satellite build cost per kg is not public. We give the budget left for it, not a verdict.
- The SpaceX design may use hardware we have no data for (e.g. space-native compute boards, thin-film arrays
  above 200 W/kg). That is exactly what the factor *k* measures: how far beyond published hardware it must go.
- Chips, links, radiation, failures and replacement are outside this comparison.
