# SpaceX's targets in our model – method and sources

Code: [eclipsa/starship.py](../eclipsa/starship.py) · Results: [results/starship.md](../results/starship.md) ·
Tests: [tests/test_starship.py](../tests/test_starship.py)

## SpaceX's public numbers

| Number | Value used | Source | Status |
|---|---|---|---|
| Compute per tonne of satellite | 100 kW/t → 10 kg/kW | SpaceX statement on the xAI merger (Feb 2026): "launching one million tonnes per year of satellites generating 100kW of computer power per tonne" adds 100 GW of AI compute a year, as reported by [DCD](https://www.datacenterdynamics.com/en/news/spacex-files-for-million-satellite-orbital-ai-data-center-megaconstellation/) and [Via Satellite](https://www.satellitetoday.com/connectivity/2026/02/02/spacex-acquires-xai-to-pursue-orbital-data-center-constellation/) | quoted by press; SpaceX's own page not read |
| Launch cost goal | "reduce the cost to reach orbit by 99% or more relative to the historical average launch cost" | [SpaceX EU prospectus](https://content.spacex.com/cms-assets/FINAL_Documents%20and%20Updates/SpaceX%20-%20EU%20Prospectus%20(Approved%20by%20Bafin)%20-%20June%205,%202026.pdf) (BaFin-approved, 5 June 2026), PDF p. 71; same text in the S-1 (SEC, 20 May 2026) | primary, read |
| Historical average launch cost | $18,500/kg (citing NASA) | same prospectus, PDF p. 71 | primary, read |
| → Starship target | ≤ $185/kg | 1 % of $18,500 | derived |
| Starship V3 payload | 100 t, fully reusable | same prospectus, PDF p. 72 | primary, read |
| Orbital compute needs full reuse | "AI compute satellites at scale need full Starship reusability to be economically compelling" | same prospectus, risk factors | primary, read |
| FCC authorization | up to 1 million satellites, granted in part 25 Nov 2026 | [CNBC](https://www.cnbc.com/2026/11/25/spacex-fcc-satellite-approval.html), [Via Satellite](https://www.satellitetoday.com/connectivity/2026/11/25/fcc-approves-spacexs-1-million-satellite-orbital-data-center-constellation/) | press |

We read "per tonne" as per tonne of the whole satellite, because it is used to turn tonnes launched into GW.

## Method

1. **Mass.** Two designs from our model: the base case (650 km dawn-dusk, batteries) and the lightest design our
   sources allow (every input at its optimistic value, 1 400 km dawn-dusk orbit with no eclipse, so no battery).
   The factor *k* = (best kg/kW) / 10 is how much lighter every subsystem would have to be, all at once.
2. **Money.** Break-even budget B = G · L / (kg per kW), with ground cost G (build cost, building life and PUE drawn
   as in Phase 4, US average power price) and module life L. "Left to build" = B − $185.

## Limits

- Satellite build cost per kg is not public. We give the budget left for it, not a verdict.
- The SpaceX design may use hardware we have no data for (e.g. space-native compute boards, thin-film arrays
  above 200 W/kg). That is exactly what the factor *k* measures: how far beyond published hardware it must go.
- Chips, links, radiation, failures and replacement are outside this comparison.
