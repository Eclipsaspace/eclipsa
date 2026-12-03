# Eclipsa Phase 1 research: orbits, communications, prior work

Compiled 2026-12-03. Scope: orbit geometry and environment, orbit data and tools, links, and prior orbital data center (ODC) projects.

Rules used in this file:
- Every number has a source URL that was opened or seen in search results while writing this file.
- "Computed (Eclipsa)" means we calculated the value ourselves from a cited formula. The calculation is shown and checked against a published table where possible.
- Confidence: **high** = primary source (paper, agency, standard, company's own technical document) that we read; **medium** = primary source seen only partly, or reliable secondary reporting of a primary source; **low** = secondary or press claim not checked against a primary source.
- Section 4 separates **verified** facts (primary source or several independent reports of a completed event) from **claims** (plans, targets, marketing).

---

## 1. Orbits

### 1a. Eclipse geometry vs altitude

Model: cylindrical umbra (no penumbra), circular orbit, Earth radius R = 6378.137 km, μ = 398600.4418 km³/s². Eclipse fraction per orbit f_E(β) = (1/π)·arccos( √(h² + 2Rh) / ((R+h)·cos β) ) when cos β > √(h²+2Rh)/(R+h), else 0. The critical beta angle is β* = arcsin(R/(R+h)). The worst case for a general LEO orbit is β = 0.

Formula source: Cooper & Nikas, "Eclipse-minimising sun-synchronous orbits in a mean-Sun rotating frame", arXiv:2611.19726 (submitted 2026-11-15), https://arxiv.org/abs/2611.19726 . The dawn-dusk values below match the paper's Table 2 exactly at 550, 800 and 1000 km, which validates our calculation.

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Orbital period, 400 km | 92.6 | min | T = 2π√((R+h)³/μ) | Computed (Eclipsa) from the Cooper & Nikas formula, https://arxiv.org/abs/2611.19726 ; inputs R = 6378.137 km, μ = 398600.4418 km³/s² | 2026-12 | high |
| Orbital period, 550 km | 95.6 | min | Paper Table 2 gives 95.6 | Cooper & Nikas, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Orbital period, 650 km | 97.7 | min | T = 2π√((R+h)³/μ) | Computed (Eclipsa) from the Cooper & Nikas formula, https://arxiv.org/abs/2611.19726 ; inputs R = 6378.137 km, μ = 398600.4418 km³/s² | 2026-12 | high |
| Orbital period, 1000 km | 105.1 | min | Paper Table 2 gives 105.1 | Cooper & Nikas, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Critical beta β*, 400 / 550 / 650 / 1000 km | 70.2 / 67.0 / 65.2 / 59.8 | deg | Above β* the orbit has no eclipse. 550 and 1000 km values match paper Table 2 | Cooper & Nikas, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Max eclipse (β = 0), 400 km | 36.1 (39.0 % of orbit) | min | f_E(0)·T. Cross-check: a 410 km / 51.6° orbit has max eclipse about 36 min per US patent "Dayside-only roll steering", https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11827382 (seen in search) | Computed (Eclipsa) from the Cooper & Nikas formula, https://arxiv.org/abs/2611.19726 ; inputs R = 6378.137 km, μ = 398600.4418 km³/s² | 2026-12 | high |
| Max eclipse (β = 0), 550 km | 35.6 (37.2 %) | min | f_E(0)·T | Computed (Eclipsa) from the Cooper & Nikas formula, https://arxiv.org/abs/2611.19726 ; inputs R = 6378.137 km, μ = 398600.4418 km³/s² | 2026-12 | high |
| Max eclipse (β = 0), 650 km | 35.4 (36.2 %) | min | f_E(0)·T | Computed (Eclipsa) from the Cooper & Nikas formula, https://arxiv.org/abs/2611.19726 ; inputs R = 6378.137 km, μ = 398600.4418 km³/s² | 2026-12 | high |
| Max eclipse (β = 0), 1000 km | 34.9 (33.2 %) | min | f_E(0)·T. Paper says "about 35 minutes" for a noon-midnight plane | Computed (Eclipsa) from the Cooper & Nikas formula, https://arxiv.org/abs/2611.19726 ; inputs R = 6378.137 km, μ = 398600.4418 km³/s² | 2026-12 | high |
| Sun-synchronous inclination, 550 / 800 / 1000 / 1400 km | 97.59 / 98.60 / 99.48 / 101.43 | deg | J2 secular nodal rate; matches paper Table 2 | Cooper & Nikas, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Dawn-dusk SSO (06:00 plane), min β over year, 550 / 800 / 1000 km | 59.0 / 58.0 / 57.1 | deg | Lower than β* so a short eclipse season exists | Cooper & Nikas Table 2, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Dawn-dusk SSO longest eclipse pass, 550 km | 21.7 | min | Worst day of year, best fixed plane | Cooper & Nikas Table 2, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Dawn-dusk SSO longest eclipse pass, 650 km | 19.7 | min | f_E(β_min)·T with i_SSO = 97.99°, β_min ≈ 90° − 23.44° − (i − 90°) = 58.6°; the same calculation reproduces the paper's 21.7 / 16.9 / 13.0 min at 550 / 800 / 1000 km | Computed (Eclipsa) from the Cooper & Nikas formula, https://arxiv.org/abs/2611.19726 ; inputs R = 6378.137 km, μ = 398600.4418 km³/s² | 2026-12 | medium |
| Dawn-dusk SSO longest eclipse pass, 800 / 1000 / 1200 km | 16.9 / 13.0 / 8.7 | min | | Cooper & Nikas Table 2, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Dawn-dusk SSO days per year with any eclipse, 550 / 800 / 1000 / 1200 km | 97 / 74 / 56 / 36 | days | Season is around one solstice (December for the 06:00 line in the paper) | Cooper & Nikas, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Dawn-dusk SSO total eclipse per year, 550 / 800 / 1000 / 1200 km | 424 / 234 / 130 / 54 | h/yr | Compare: 550 km has 8766 h/yr total, so about 4.8 % eclipse | Cooper & Nikas Table 2, https://arxiv.org/pdf/2611.19726 | 2026-11 | high |
| Altitude above which a fixed SSO plane is eclipse-free all year | about 1400 | km | Node window only 3.7° wide at 1400 km, wider higher up | Cooper & Nikas, https://arxiv.org/abs/2611.19726 | 2026-11 | high |
| Real-mission check: BRITE dawn-dusk SSO eclipse | about 20 min per 100 min orbit, Nov to Feb | min | Altitude not given in the snippet; same order as the table values | BRITE Constellation paper, https://arxiv.org/pdf/1608.00282 (seen in search) | 2016 | low |
| Typical SSO altitude range | 600-800 | km | | Wikipedia "Sun-synchronous orbit", https://en.wikipedia.org/wiki/Sun-synchronous_orbit (seen in search) | n/a | low |

### 1b. Atmospheric drag and orbital lifetime

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Natural lifetime at 400 km | about 3 months to more than 8 years | time | Low ballistic coefficient + high solar flux to high ballistic coefficient + low flux; SALT propagator, NRLMSISE-00, Cd 2.2 | Crisp et al., "The Benefits of Very Low Earth Orbit for Earth Observation Missions", arXiv:2007.07699 (Prog. Aerosp. Sci.), https://arxiv.org/pdf/2007.07699 | 2020-07 | high |
| Post-mission lifetime below 450 km | less than 25 | years | "regardless of the solar environment and satellite size and mass" | Crisp et al., https://arxiv.org/pdf/2007.07699 | 2020-07 | high |
| Orbits below 500 km | generally less than 25 | years | Citing Oltrogge & Chao | Crisp et al., https://arxiv.org/pdf/2007.07699 | 2020-07 | high |
| Starlink altitudes (below 600 km): natural deorbit | 5 years or less | years | Depends on altitude and design; company document | SpaceX, "Commitment to Space Sustainability", https://api.starlink.com/public-files/Commitment%20to%20Space%20Sustainability.pdf (seen in search) | n/a | medium |
| FCC rule: deorbit after end of mission (US-licensed LEO) | 5 | years | Adopted 2022 (replaces 25-year guideline for FCC licensees) | TechCrunch, "FCC rules satellites must deorbit within 5 years", https://techcrunch.com/2022/09/29/fcc-rules-satellites-must-deorbit-within-5-years-of-ending-mission (seen in search) | 2022-09 | medium |
| Solar-cycle effect example: 1U CubeSat lifetime | 2.2 (launch Jan 2025, near max) vs 1.05 (launch one year earlier) | years | Shows lifetime is very sensitive to launch epoch | MIT thesis "The Effect of the Solar Cycle on Satellite Orbital Lifetime", https://dspace.mit.edu/handle/1721.1/163035 (seen in search) | 2025 | low |
| LEO density in Solar Cycle 25 vs forecast | 2-3x higher than predicted | ratio | Capella constellation; low-drag mode gave +24 % lifetime | Shambaugh, "Doing Battle with the Sun", arXiv:2406.08342, https://arxiv.org/abs/2406.08342 | 2024-06 | high |
| Feb 2022 storm: Starlink satellites lost | 38 of 49 (SpaceX first said "up to 40") | satellites | Launched 2022-02-03 at low insertion altitude; drag up to 50 % higher. Search summary only; candidate URLs: NASA SVS https://svs.gsfc.nasa.gov/hyperwall/index/data/a000000/a005100/a005193/cap5193.txt.html , NOAA repository https://repository.library.noaa.gov/view/noaa/53091/noaa_53091_DS1.pdf , Space.com https://www.space.com/spacex-starlink-satellites-lost-geomagnetic-storm | search summary | 2022 | low |
| Decay time at 800 km | about 100-150 | years | ESA-attributed statement; lifetimes rise steeply above ~700 km to decades and centuries (Rubin Observatory report) | Search summary; candidate URLs: Universe Today chart https://www.universetoday.com/articles/how-long-will-spacejunk-take-to-burn-up-heres-a-handy-chart ; Rubin LSST report https://arxiv.org/pdf/2509.19758 | n/a | low |
| Region where natural decay takes centuries | above 1,100 | km | | ESA Space Environment Report 2026 image page, https://www.esa.int/ESA_Multimedia/Images/2026/09/Changing_orbital_landscape_2026_Space_environment_report (seen in search) | 2026-09 | low |

### 1c. Debris and collision avoidance

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Starlink avoidance maneuvers, 2023-06-01 to 2023-11-30 | 24,410 | maneuvers | About 6 per satellite; SpaceX semiannual report to FCC filed 2023-12-29 | Space.com, https://www.space.com/spacex-starlink-collision-avoidance-maneuver-growth-stalls | 2024-01-15 | medium |
| Starlink maneuvers, 6 months to 2023-05-31 | 25,299 | maneuvers | | Same | 2024-01-15 | medium |
| Starlink maneuvers, Dec 2024 to May 2025 | 144,404 | maneuvers | Search summary only; candidate URL: Ground News https://ground.news/article/starlink-performed-144-000-collision-avoidance-maneuvers-between-december-and-may-wants-equal-reporting-rules-for-all-space-intel-report | search summary | 2025-07 | low |
| Starlink maneuvers, Jun to Nov 2025 | 148,696 | maneuvers | Figure is in the article URL itself | Altagrove, https://www.altagrove.com/grovewire-news/spacex-148696-starlink-collision-maneuvers-in-6-months-ending-nov-30-continued-issues-with-operators-slipshod-reporting (seen in search) | 2026-01 | low |
| Starlink maneuvers, Dec 2025 to May 2026 | 207,152 (Gen1 65,137 + Gen2 142,015) | maneuvers | ~36 per Gen1 satellite per year, ~46 per Gen2 satellite per year | SpaceX, "Gen 1 and Gen 2 Semi-Annual Reports" to FCC (primary), https://api-prod.fcc.gov/icfs-attachment/exp/api/v1/bff0244acfb947505791bf252f851ce6 | 2026-07-01 | high |
| Starlink maneuver threshold | collision probability > 3e-7 | probability | Industry standard 1e-4; other operators maneuvered fewer than 20 times for SpaceX in the period | Same FCC report, https://api-prod.fcc.gov/icfs-attachment/exp/api/v1/bff0244acfb947505791bf252f851ce6 | 2026-07-01 | high |
| Starlink controlled deorbits, Dec 2025 to May 2026 | 260 | satellites | Mostly v1.0/v1.5; disposal reliability > 99 % | Satnews, https://satnews.com/2026/07/05/spacex-controlled-deorbit-report-discloses-decommissioning-of-260-starlink-satellites-over-six-months/ | 2026-07-05 | medium |
| Starlink satellites lowered to 480 km | 4,400 | satellites | After a close approach by a Chinese satellite in Dec 2025 | The Implicator, https://www.implicator.ai/spacex-asks-to-put-one-million-data-centers-in-orbit-the-math-says-otherwise.md | 2026-01-31 | low |

Note: only the Dec 2025 to May 2026 SpaceX report was read in the original (FCC ICFS attachment above). Earlier periods still rely on news summaries.

---

## 2. Orbit data and tools

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| CelesTrak GP formats | CSV, JSON, JSON-PP, OMM XML, OMM KVN, TLE/3LE, 2LE | - | | CelesTrak "Current GP Element Sets", https://celestrak.org/NORAD/elements/ | page current as of 2026-12-03 | high |
| CelesTrak GP update frequency | once every 2 | h | Server message when re-downloading too early ("Data is updated once every 2 hours"); repeated downloads within the window are refused | https://celestrak.org/NORAD/elements/gp.php?GROUP=starlink&FORMAT=csv | 2026-12-03 | high |
| Catalog number change | 6-digit NORAD numbers (100000+) since 2026-07-11; not available as TLE | - | Use OMM/CSV/JSON, not TLE, in Eclipsa code | CelesTrak, https://celestrak.org/NORAD/elements/ | 2026-12-03 | high |
| CelesTrak "active" group size | 16,924 | objects | Counted rows of the CSV download on 2026-12-03 ~21:07 UTC | https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=csv | 2026-12-03 | high |
| Starlink: in orbit / working / launched | 11,181 / 11,166 / 13,122 | satellites | McDowell tracker; data CC-BY; 9,277 operational in shells | J. McDowell, Starlink statistics, https://planet4589.org/space/con/star/stats.html | 2026-12-01 | high |
| Starlink count in CelesTrak `GROUP=starlink` | not counted | - | The download was rate-limited after a first partial read. Retry after the 2-hour window and count the rows | https://celestrak.org/NORAD/elements/gp.php?GROUP=starlink&FORMAT=csv | 2026-12-03 | - |
| SGP4 + TLE error rule of thumb | about 1 km at epoch, growing 1-3 km/day | km | Widely quoted heuristic, not a guarantee | Wikipedia "Simplified perturbations models", https://www.wikipedia.org/wiki/SGP4 (seen in search); Vallado et al. "Revisiting Spacetrack Report #3", https://celestrak.org/publications/AIAA/2006-6753/ | 2006 / n/a | medium |
| SGP4 error on Starlink, 6 h after epoch | about 1 | km | Median L2 position error, 24,641 TLE pairs, 501 satellites, April 2026 | Jankovic, "How long can you trust a Starlink TLE?", arXiv:2605.19850, https://arxiv.org/abs/2605.19850 | 2026-05 | high |
| SGP4 error on Starlink, 7 days after epoch | about 38 (SGP4) / 76 (high-fidelity from TLE) | km | Grows like a power law; for maneuvering satellites old TLEs are much worse than 1-3 km/day | Same | 2026-05 | high |
| Older TLE study | about 1.5 | km/day | Four specific satellites | "Improved orbit predictions using two-line elements", https://arxiv.org/pdf/1002.2277 (seen in search) | 2010 | medium |
| Skyfield (Python) | MIT license; v1.55 on PyPI | - | Active (last push 2026-09) | GitHub API, https://github.com/skyfielders/python-skyfield ; PyPI | 2026-12-03 | high |
| sgp4 (Python, Brandon Rhodes) | MIT license; v2.27 on PyPI | - | Active (last push 2026-11) | https://github.com/brandon-rhodes/python-sgp4 ; https://pypi.org/pypi/sgp4/ | 2026-12-03 | high |
| poliastro | MIT license, **archived** (read-only since 2023) | - | Do not build on it | https://github.com/poliastro/poliastro | 2026-12-03 | high |
| hapsira (poliastro fork) | MIT license; v0.18.0 on PyPI | - | Last repo push 2024-05, low activity | https://github.com/pleiszenburg/hapsira ; https://hapsira.readthedocs.io | 2026-12-03 | high |
| Orekit (Java, Python wrapper exists) | Apache-2.0 | - | Active; industrial-grade flight dynamics | https://github.com/CS-SI/Orekit | 2026-12-03 | high |
| CesiumJS (3D globe in browser) | Apache-2.0 | - | Active; good for web 3D orbit views | https://github.com/CesiumGS/cesium | 2026-12-03 | high |

---

## 3. Communications

### 3a. Optical inter-satellite links (ISL)

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Starlink laser transceiver rating | 100 | Gbps | Hackaday names "100 Gbps laser transceivers". A 200 Gbps peak appears only in search summaries (unverified) | Hackaday (reporting PCMag on SpaceX's Travis Brashears, SPIE Photonics West 2024-01-30), https://hackaday.com/2024/02/05/starlinks-inter-satellite-laser-links-are-setting-new-record-with-42-million-gb-per-day/ | 2024-02-05 | medium |
| Starlink lasers in fleet / data carried / aggregate | over 9,000 lasers / over 42 PB per day / 5.6 Tbps | count / PB/day / Tbps | Longest link 5,400 km; links held for weeks; 99.99 % uptime claimed. 266,141 acquisitions/day appears only in a search summary | Hackaday, same URL | 2024-02-05 | medium |
| Starlink ISL as quoted by Google | about 100 Gbps up to about 7,500 km | Gbps | | Suncatcher paper, arXiv:2511.19468, https://arxiv.org/html/2511.19468v1 | 2025-11 | high |
| SDA OCT Standard 4.0.0: Ethernet throughput | up to 2.5 | Gbps | LDPC (5G NR) FEC; burst-mode low-rate protocols 48.9 / 36.7 Mbps for 20,000 km range; ranges 5,500 km and 20,000 km specified | SDA OCT Standard 4.0.0, https://www.sda.mil/wp-content/uploads/2024/07/SDA_OCT_Standard_4.0.0_final-20240701.pdf | 2024-06-28 | high |
| SDA OCT version for Tranche 1 / Tranche 3 | v3.0.1 (T1 only) / v3.2.0 standard of record for T3 | - | | SDA resources, https://www.sda.mil/home/work-with-us/resources/ (seen in search) | 2025 | medium |
| Mynaric CONDOR Mk3 data rate | 0.313-2.5 | Gbps | SDA OCT T0/T1 compliant; link > 6,500 km; 22-38 V DC input; mass and power not published (datasheet on request) | Mynaric product page, https://mynaric.com/products/space/condor-mk3/ (seen in search) | n/a | medium |
| Mynaric CONDOR Mk3 optical-head mass | -30 % vs Mk2 | relative | No absolute kg found | Mynaric release, https://mynaric.com/news/mynaric-releases-next-generation-ultra-fast-scalable-optical-communications-terminal-for-satellite-applications (seen in search) | 2021-08 | low |
| Tesat SCOT80 mass | 11.9 | kg | 80 mm aperture; up to 8,000 km | esut.de, https://esut.de/en/2024/12/meldungen/55227/tesat-liefert-optische-kommunikationsterminals-scot80-fuer-gps-iii-demonstration/ (seen in search) | 2024-12 | low |
| Tesat SCOT80 power | 60-80 | W | Depends on data rate | Same; satnow listing, https://satnow.com/products/laser-communication-terminals/tesat-spacecom-gmbh-co-kg/155-1423-scot80 (seen in search) | 2024-12 | low |
| Tesat SCOT80 data rate | 2.5 / 10 (listing); "up to 100" (later press) | Gbps | Sources disagree | satnow listing (above); esut.de 2025-11, https://esut.de/2025/11/meldungen/64837/tesat-kommunikationsterminals-fuer-scot80-gps-demonstration/ (seen in search) | 2024-2025 | low |
| Axiom/Kepler ODC node optical link | 2.5 | Gbps per link | SDA Tranche 1 compatible; 10 Gbps+ planned | Axiom Space ODC page, https://www.axiomspace.com/odc | 2026 | medium |
| Suncatcher: required ISL bandwidth | about 10 | Tbps per link (aggregate) | For ML-cluster-level interconnect | Suncatcher paper, https://arxiv.org/html/2511.19468v1 | 2025-11 | high |
| Suncatcher: DWDM design | 24 ch x 100 GHz grid = 9.6 Tbps bidirectional; 12.8 Tbps with 75 GHz grid | Tbps | Commercial DWDM transceivers need ~hundreds of µW received (about -18 dBm per channel) vs about 1 µW for long-range ISL | Same | 2025-11 | high |
| Suncatcher: bench demo | 800 Gbps each way (1.6 Tbps total) | Gbps | Single transceiver pair, short free-space path in the lab | Same; Google Research blog, https://research.google/blog/exploring-a-space-based-scalable-ai-infrastructure-system-design/ | 2025-11 | high |
| Suncatcher: why tight formation | received power scales with 1/d²; at 5,000 km beam spot ≥ 95 m and best-case received power 1.6 µW; 10 cm aperture reaches ~300 km for 24-way DWDM; spatial multiplexing 2x2 at 2.5 km, 4x4 at 0.63 km, 8x8 at 0.15 km | various | Link budget assumes 5 W EDFA, 1.55 µm | Suncatcher paper, https://arxiv.org/html/2511.19468v1 | 2025-11 | high |
| Suncatcher: formation | 81 satellites, cluster radius 1 km, neighbor distance 100-200 m, 650 km dawn-dusk SSO | - | J2 drift held < 3 m/s/yr per km from reference orbit | Same | 2025-11 | high |

### 3b. Ground links and latency

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| NASA/MIT LL TBIRD optical downlink rate | 200 | Gbps | 3U payload on 6U CubeSat (PTD-3), 530 km SSO, launched 2022-05-25; ~1 W EDFA, COTS 100 Gbps transceivers | Riesing et al., "Operations and Results from the 200 Gbps TBIRD Laser Communication Mission", SSC23, https://ntrs.nasa.gov/api/citations/20230010511/downloads/TBIRD_Smallsat_2023_v2.pdf | 2023-08 | high |
| TBIRD data per pass | 4.8 TB error-free in 5 min (2023-05-17) | TB | 60+ passes; 1 m ground telescope (OCTL) with adaptive optics | Same | 2023-08 | high |
| Ka-band record (EO satellite to ground) | 3.6 | Gbps | JAXA ALOS-4, July 2024 | JAXA, https://www.satnavi.jaxa.jp/en/news/2025/01/23/10426/ (seen in search) | 2025-01 | medium |
| Ka-band small-sat radio peak | about 10 | Gbps | Planet HSD3 paper; peak rate, not operational record | Planet radio SSC19, https://courses.grainger.illinois.edu/CS598WSI/sp2021/Papers%5CPlanetRadio_SSC19.pdf (seen in search) | 2019 | low |
| Ka-band rain/humidity SNR swing | 3-8 | dB | Why adaptive coding is needed | Same search result set (Ka-band transmitter paper, https://digitalcommons.usu.edu/smallsat/2025/E-S11-2025/5) | 2025 | low |
| Starlink V3 per-satellite capacity (design) | 1 Tbps down / 160 Gbps up | Gbps | First V3s reported deployed by Starship in late Sept 2026; flight number and date differ between reports | Tom's Hardware, https://www.tomshardware.com/service-providers/network-providers/spacex-shows-off-massive-new-v3-starlink-satellites-expanded-technology-will-deliver-gigabit-internet-to-customers-for-the-first-time-and-enable-60-tera-bits-per-second-downlink-capacity (seen in search) | 2025-2026 | low |
| One-way light time straight down (zenith), 400 / 550 / 650 / 1000 km | 1.33 / 1.83 / 2.17 / 3.34 | ms | t = h / c, c = 299,792.458 km/s (SI defined value). Slant paths to a ground station at low elevation are longer; not computed here | Computed (Eclipsa); vacuum vs fiber speed as in https://arxiv.org/pdf/1811.10737 | 2026-12 | high |
| Light in fiber | about 204,000 km/s, about 5 µs/km | - | Vacuum laser links are ~1.47x faster than fiber over the same path | "Dissecting Latency in the Internet's Fiber Infrastructure", https://arxiv.org/pdf/1811.10737 ; CommScope white paper, https://www.commscope.com/globalassets/digizuite/2799-latency-in-optical-fiber-systems-wp-111432-en.pdf (seen in search) | 2018 / n/a | medium |

---

## 4. Prior work on orbital data centers

### Google Project Suncatcher
- **Verified (paper):** Preprint arXiv:2511.19468 "Towards a future space-based, highly scalable AI infrastructure system design" (2025-11-22), https://arxiv.org/abs/2511.19468 ; blog https://research.google/blog/exploring-a-space-based-scalable-ai-infrastructure-system-design/ . Design: 81-satellite cluster, radius 1 km, 650 km dawn-dusk SSO, TPUs linked by DWDM optical ISLs (~10 Tbps per link target; 1.6 Tbps bench demo). Radiation: Trillium TPU v6e in 67 MeV protons, ~150 rad(Si)/yr expected (750 rad over 5 yr shielded), HBM irregularities from 2 krad, no hard failure up to 15 krad. Power proxy: Starlink v2 mini ~105 m² array, ~28 kW, 575 kg.
- **Economics in the paper (claim/model):** launch below $200/kg by ~2035 (needs ~180 Starship launches/yr on a 20 % learning curve); at $200/kg launched power cost $810-7,500/kW/yr vs $570-3,000/kW/yr for US terrestrial ML data center power. Today's Falcon 9 ~$3,600/kg gives $14,700/kW/yr. No thermal or drag numbers in the paper.
- **Verified (event):** First prototype built with Planet launched 2026-10-01 on SpaceX Transporter-18; Google reports contact and normal operation, https://blog.google/innovation-and-ai/models-and-research/google-research/project-suncatcher-prototype/ . The blog does not give the number of TPUs, mass or orbit. Two more Planet prototypes are planned for early 2027 to test laser links. A search summary says the satellite carries four TPUs but can run only one at a time (candidate URL https://gcn.com/google-project-suncatcher-ai-satellite/22842/, not opened; low confidence). The blog says a peer-reviewed version is in *Joule* (we did not open it).

### Starcloud (formerly Lumen Orbit)
- **Verified (white paper):** "Why we should train AI in space", v1.03, September 2024, https://starcloudinc.github.io/wp.pdf . Proposes a 5 GW cluster in dawn-dusk SSO with a ~4 km x 4 km array (22 % Si cells, 90 % fill). Capacity factor > 95 % in orbit vs 24 % US median solar. Radiator: 633 W/m² net at 20 °C (two-sided, ε 0.92, α 0.09). Launch assumed $5 M per launch with 100 t to LEO/SSO, which the paper calls "approximately $30 per kilogram". $5 M / 100 t is actually $50/kg, an internal inconsistency. 40 MW, 10-year Table 1: $167 M on land vs $8.2 M in space. The table counts only the items that differ; it assumes the satellite bus costs about the same as a building and that other hardware is equal, so it is not a full cost. One launch carries ~40 MW (300 racks x 120 kW). ~$30-50/kg launch does not exist today.
- **Verified (event):** Starcloud-1 (~60 kg) launched 2025-11-02 on SpaceX with one NVIDIA H100, https://datacenterfrontier.com/site-selection/article/55337494/starcloud-launches-orbital-ai-data-center-with-nvidia-h100-gpu ; NVIDIA blog https://blogs.nvidia.com/blog/starcloud/ (2025-10-15). Ran Gemma inference (company claim). Reports conflict on training: TechCrunch and others say a model (nanoGPT) was trained in orbit, while Data Center Frontier says the mission was not AI training. A second GPU (A6000) failed at launch. $170 M Series A at $1.1 B valuation (2026-03-30), https://techcrunch.com/2026/03/30/starcloud-raises-170-million-series-ato-build-data-centers-in-space . IEEE Spectrum reports the H100 ran below full power because its radiator was too small, https://spectrum.ieee.org/orbital-data-center-hype (medium).
- **Claims:** Starcloud-2 in 2026 (Blackwell, AWS blade, large deployable radiator). Starcloud-3: 200 kW, ~3 t, for Starship, ~$0.05/kWh if launch is ~$500/kg (TechCrunch, above). An FCC application for 88,000 satellites is reported by IEEE Spectrum (not checked against FCC).

### ESA / Thales Alenia Space ASCEND
- **Verified (press release):** Feasibility study results announced 2024-06-27, https://thalesaleniaspace.com/en/press-releases/thales-alenia-space-reveals-results-ascend-feasibility-study-space-data-centers-0 . Consortium: Thales Alenia Space, Carbone 4, VITO, Orange Business, CloudFerro, HPE, ArianeGroup, DLR, Airbus DS. It is a **European Commission (Horizon Europe)** study, CORDIS project 101082517, https://cordis.europa.eu/project/id/101082517/reporting . It is not an ESA study, although it is often called "ESA ASCEND".
- **Claims:** Needs a launcher 10x less emissive over its lifecycle for a carbon benefit; target 1 GW before 2050; ROI of "several billion euros" by 2050; robotic in-orbit assembly (EROSS IOD). A ~1,400 km orbit is reported by Orange Hello Future, https://hellofuture.orange.com/en/lower-emissions-and-reinforced-digital-sovereignty-the-plan-for-datacentres-in-space (seen in search, low). This fits the ~1,400 km eclipse-free SSO limit in Section 1a.

### Axiom Space ODC nodes
- **Verified (company):** Two ODC nodes launched 2026-01-11 on the first tranche of Kepler Communications optical relay satellites, with 2.5 Gbps optical links (SDA Tranche 1 compatible). AxDCU-1 prototype (Red Hat Device Edge) ran on the ISS from fall 2025, https://www.axiomspace.com/odc . We found no independent confirmation of the node launch (medium).
- **Claims:** grow from kilowatts to megawatts by 2030. Kepler host satellites ~260 kg each (The Register, 2025-04-09, https://www.theregister.com/2025/04/09/data_centers_leo_axiom_space/, seen in search).

### Lonestar Data Holdings (lunar)
- **Verified:** "Freedom" payload (~1 kg, 8 TB SSD) flew on Intuitive Machines' Athena (IM-2), launched 2025-02-26 on Falcon 9, https://spectrum.ieee.org/data-center-on-the-moon . Athena landed on its side on 2025-03-06. Lonestar says the payload ran tests in transit and survived, https://www.fox13news.com/news/lunar-data-center-intact-despite-lunar-landers-botched-landing-st-pete-company-says (company claim, low).
- **Claims:** future data storage at lunar L4/L5 points and in lava tubes. This is storage and disaster recovery, not compute.

### Aetherflux "Galactic Brain"
- **Claims only:** Announced 2025-12-09; first commercial ODC node targeted for Q1 2027; based on the company's space solar power and power-beaming work, with a power-beaming demo in 2026, https://www.space.com/technology/startup-announces-galactic-brain-project-to-put-ai-data-centers-in-orbit ; https://www.theregister.com/2025/12/10/aetherflux_space_datacenter_2027/ (seen in search). No technical numbers published.

### SpaceX / xAI / Musk
- **Verified (filing exists):** FCC application filed 2026-01-30 for **up to 1,000,000 satellites** as an orbital data center, 500-2,000 km, inclined and sun-synchronous shells up to 50 km thick, optical ISLs, solar power, https://satnews.com/2026/01/31/spacex-files-fcc-application-for-million-satellite-orbital-data-center/ ; https://www.engadget.com/science/space/spacex-wants-to-launch-a-constellation-of-a-million-satellites-to-power-ai-needs-175607771.html . SpaceX asked for a waiver of the FCC milestones (50 % in 6 years, 100 % in 9 years) (The Implicator, low). iTnews calls the January 1M-satellite application "Starmind" (500-2,000 km), https://www.itnews.com.au/news/spacex-applies-to-launch-100000-gen3-starlink-satellites-627243 (2026-07-09). **Unverified:** a Sept 2026 FCC public notice accepting a "100,000-satellite" plan was reported (https://www.advanced-television.com/2026/09/21/fcc-accepts-starlink-100000-satellite-plan-for-filing/, 403 when opened, seen in search only). It is unresolved whether it refers to Starmind or to the 100,000-satellite Gen3 application below. Acceptance for filing is not approval.
- **Verified (separate filing):** Gen3 Starlink application SAT-LOA-20260630-00264 (2026-06-30) for 100,000 satellites at ~323-477 km, https://lightreading.com/satellite/spacex-and-a-startup-file-separate-plans-to-deploy-100k-satellites . **Probable mix-up (unverified):** some search summaries tie "10 GW of orbital compute" to SpaceX's Gen3 filing. Light Reading gives 10 GW only for the startup **Orbital Compute Inc.** (100,000 satellites, 100 kW each), and the iTnews article on the Gen3 filing has no GW figure. We found no primary source for a SpaceX 10 GW figure.
- **Claims (unverified wording):** "1 million tonnes per year at 100 kW of compute per tonne = 100 GW per year" is reported from the filing or the IPO prospectus, https://fourweekmba.com/ai-spacex-seeks-1m-orbital-data-center-satellites-90x-starlink/ (seen in search, low). We did not see the primary text. Musk post (Nov 2025): "Simply scaling up Starlink V3 satellites, which have high speed laser links, would work" (seen in search, https://www.notebookcheck.net/Elon-Musk-confirms-SpaceX-plans-for-orbital-data-centers.1152386.0.html, low). "AI1" compute satellite: 120 kW payload, 150 kW peak, https://www.tomshardware.com/uk/tech-industry/spacex-details-its-ai1-compute-satellite (headline only, low). A "1 TW" goal also appears in coverage (low).

### Blue Origin
- **Verified (filing exists):** FCC filing 2026-03-19 for "Project Sunrise", more than 50,000 data-center satellites, with a separate "TeraWave" comms backbone; no orbit details in the filing coverage, https://www.techcrunch.com/2026/03/20/jeff-bezos-blue-origin-enters-the-space-data-center-game/ . The 51,600 count appears in other coverage (Bisnow, seen in search, low).
- **Claims:** Bezos (Italian Tech Week, Oct 2025): gigawatt-scale orbital data centers could beat terrestrial ones within 10-20 years, https://www.theregister.com/2025/10/03/bezos_space_dcs/ (seen in search, medium).

### Other filers mentioned
- Orbital Compute Inc.: up to 100,000 satellites, ~10 GW at 100 kW each, FCC filing June 2026 (Light Reading, above, medium).
- CASC (China): two megaconstellations totaling 200,000 satellites, "Space Cloud" target 2030 (The Implicator, low).

### Critical and independent analyses (2025-2026)
- **Turyshev, "Orbital Data Centers: Spacecraft Constraints and Economic Viability", arXiv:2604.27197 (2026-04-29), https://arxiv.org/abs/2604.27197 .** For a 1 MW case: 5,640 m² solar array (beginning of life), 2,500 m² radiator, 29.4 kg/kW for PV + storage + radiator, 34-59 kg/kW with fixed spacecraft mass. At ~40 kg/kW and a terrestrial benchmark of 10-40 k$/kW, only $250-1,000/kg is left for launch plus spacecraft build, 3.4-13.5x below today's Falcon 9 price. Conclusion: in-space preprocessing and edge compute are credible early uses; general cloud compute needs very low cost and low ground-link demand. (high)
- **Forethought, "Will We Really Put Data Centers in Space?" (Parrack & Moorhouse, 2026-05-22), https://www.forethought.org/research/will-we-really-put-data-centers-in-space .** Cost parity at about $100/kg launch; thermal hardware 2-5 % of total cost; radiator 163-346 W/kg vs ~13 W/kg ISS-era; 8.4-17.6 kg/kW for the power system; 5-year cost per GW $30.3-48.2 B (ODC) vs $37.6 B (grid). Bandwidth and chip failure are the hardest problems. (medium, not peer-reviewed)
- **IEEE Spectrum / ABI Research (2026-07-01), https://spectrum.ieee.org/orbital-data-center-hype .** A 700 W H100 needs ~1.4 m² of radiator at 60 °C; a 40 kW rack needs ~80 m²; 1 M satellites at 60 per Starship is ~16,666 launches vs ~7,000 orbital launches in all history; SpaceX flew 165 orbital missions in 2025. (medium)
- **Li et al., "AI Infrastructure in Space: How Far Can We Go?", arXiv:2608.21034 (2026-08-21), https://arxiv.org/abs/2608.21034 .** In-orbit case studies (BUPT-1/2) report that usable compute is bounded by thermal and energy limits and that thermal interruptions force checkpoint and recovery work. (medium, abstract only)

---

## Gaps and open questions

1. **Primary SpaceX texts not read:** the FCC 1M-satellite "Starmind" application, the Gen3 application SAT-LOA-20260630-00264, the Sept 2026 FCC public notice and the IPO prospectus. The 100 kW/t and 100 GW/yr numbers stay "unverified" until we read them in FCC ICFS/IBFS or SEC EDGAR.
2. **Starlink maneuver counts:** the Dec 2025 to May 2026 count (207,152) is now from the primary FCC report. The earlier half-year reports (2024 to Nov 2025) still rely on news summaries; pull them from FCC ICFS the same way.
3. **CelesTrak Starlink count:** not counted because of the 2-hour rate limit. Eclipsa code must cache GP data and download each group at most every 2 hours. Use OMM/JSON (6-digit catalog numbers since 2026-07-11).
4. **Terminal mass and power:** no vendor datasheet found for Mynaric CONDOR Mk3 or the Starlink laser. Tesat SCOT80 values (11.9 kg, 60-80 W) come only from a trade press article. Ask vendors or find conference papers.
5. **Suncatcher prototype details:** orbit, mass and TPU count not published by Google. The *Joule* paper was not opened.
6. **Drag model:** we have ranges (400 km: 3 months to 8+ years; < 500 km: < 25 years; 800 km: ~100-150 years, low confidence), but no sourced lifetime for 550, 650 or 1000 km and no lifetime table for our satellite. Phase 2 should run a decay model (e.g., NRLMSISE-00 or JB2008 with a Solar Cycle 25/26 F10.7 forecast) for the real area-to-mass ratio of an ODC, which is dominated by large solar arrays and radiators. This makes drag much larger than for compact satellites.
7. **Eclipse model limits:** our numbers use a cylindrical umbra without penumbra or atmospheric refraction, and a fixed 06:00 plane. Real values differ by roughly ±1 min. The Cooper & Nikas paper states that its model was checked against full propagation.
8. **Ground bandwidth for an ODC** has no agreed figure. TBIRD (200 Gbps optical, needs clear sky) and Ka (~3.6 Gbps record) differ by about 50x. We need a cloud-cover availability model for optical ground stations.
9. **ASCEND full report** (orbit, MW per module, mass) was not found. Only press releases were read. The 1,400 km orbit figure is from secondary coverage.
10. **Starcloud-1 power and orbit**, and whether the H100 ran at full power, are not published by the company.
