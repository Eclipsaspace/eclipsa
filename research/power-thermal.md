# Eclipsa — Phase 1 research: POWER and THERMAL inputs

Compiled 2026-12-03. Scope: inputs for the power (solar, batteries, power electronics) and thermal (radiators, environment, chip and coolant temperatures) parts of the orbital data-center model.

Rules used in this file:
- Every number has a URL that was opened (PDF text extracted or page read). Values seen only in search-result snippets are marked "snippet only" with confidence **low**.
- **Derived** means our own arithmetic from sourced inputs; the formula and inputs are given.
- Basis matters: cell vs array W/kg; planform (one side of the panel) vs radiating area (both sides) for radiators; BOL (beginning of life) vs EOL (end of life).
- Constants used for derivations: σ = 5.670e-8 W m⁻² K⁻⁴ (as used in NASA TM-2001-211222 and the Starcloud white paper).

---

## 1. Solar constant and irradiance

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Total solar irradiance (TSI) at 1 AU, modern measurement | 1361.6 ± 0.3 | W/m² | For the 2019 solar minimum (TSIS-1). SORCE established "1361". | NASA GSFC, Solar Irradiance — Science, https://earth.gsfc.nasa.gov/climate/projects/solar-irradiance/science | page accessed 2026-12-03 | high |
| Solar-cycle variation of TSI | ~0.1 | % | About ±1.4 W/m² over an 11-year cycle (derived: 0.1 % × 1361). | same as above | accessed 2026-12-03 | high |
| Solar irradiance (NASA Earth fact sheet) | 1361.0 | W/m² | — | NASA NSSDC Earth Fact Sheet, https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html | updated 2024-11-15 | high |
| Solar constant (ECSS standard value) | 1366.1 | W/m² | Older engineering standard; sources disagree by ~5 W/m² (1361 vs 1366 vs 1367). Use 1361 for new work, keep 1366/1367 when matching cell datasheets. | ECSS-E-ST-10-04C Table 6-2 (SPENVIS mirror), https://spenvis.oma.be/ecss/e_st_10_04c/ecss_06_03_02.htm | ECSS-E-ST-10-04C (2008) | high |
| Flux at aphelion (~4 July) | 1321.6 | W/m² | NASA STEM gives 1322 (from S0 = 1367). | ECSS (above); NASA TM-2001-211222 STEM User's Guide, https://ntrs.nasa.gov/api/citations/20020001443/downloads/20020001443.pdf | 2008; Oct 2001 | high |
| Flux at perihelion (~3 January) | 1412.9 | W/m² | NASA STEM gives 1414. Seasonal swing ≈ ±3.3 % (Earth orbit e = 0.0167). | same as above | 2008; Oct 2001 | high |
| Design hot / cold solar flux | 1419 / 1317 | W/m² | STEM: seasonal max/min ±5 W/m² uncertainty. | NASA TM-2001-211222 (above) | Oct 2001 | high |
| Reference spectrum for space cells | AM0, 1367 or 1353 | W/m² | Cell datasheets quote efficiency at a stated irradiance (Azur: 1367 and 1353). Always note it. | AZUR SPACE 3G30-Advanced (8x8) datasheet, https://www.azurspace.com/media/uploads/file_links/file/bdb_00010892-01-00_tj3g30-advanced_8x8.pdf | 2025-04-11 | high |
| Space vs ground productivity of a panel | up to 8× | — | Google's claim for a panel "in the right orbit" (dawn-dusk SSO, near-continuous sun). Starcloud says ~40 % higher irradiance than on the ground. | Google Research blog "Exploring a space-based, scalable AI infrastructure system design", https://research.google/blog/exploring-a-space-based-scalable-ai-infrastructure-system-design/ ; Starcloud white paper v1.03, https://starcloudinc.github.io/wp.pdf | 2025-11-04; Sept 2024 | medium (claims, not measurements) |

---

## 2. Solar cells and arrays

### 2a. Cells

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Triple-junction InGaP/GaAs/Ge cell efficiency, BOL (Azur 3G30C-Advanced bare cell) | 29.3 | % | At AM0 1367 W/m², 28 °C. 29.6 % at 1353 W/m². CIC (cell+coverglass): 29.0 %. | AZUR SPACE 3G30-Advanced (8x8) datasheet (URL above) | 2025-04-11 | high |
| Same cell after 1 MeV e⁻ fluence 5e14 / 1e15 / 1e16 e/cm² | 27.2 / 26.1 / 18.5 | % | CIC: 26.9 / 25.8 / 18.3. At 5e13: 28.2; 2.5e14: 27.7. Retained fraction at 1e15 ≈ 89 % (derived 26.1/29.3). | same | 2025-04-11 | high |
| Cell temperature coefficient of Vmp (BOL) | -6.7 | mV/°C | Vmp 2400 mV BOL → ≈ -0.28 %/°C (derived). Valid 28–140 °C. | same | 2025-04-11 | high |
| Cell areal mass (bare / CIC with 100 µm coverglass) | ≤86 / ≤118 | mg/cm² | = 0.86 / 1.18 kg/m². Thickness 150 / 280 µm. | same | 2025-04-11 | high |
| CIC solar absorptivity | ≤0.91 | — | With 100 µm AR coverglass (matters for array temperature). | same | 2025-04-11 | high |
| CIC power density (derived) | ~396 | W/m² | Derived: 0.29 × 1367. Cell-level only (no packing factor, no wiring). | derived from Azur datasheet | — | high (as arithmetic) |
| CIC specific power (derived) | ~336 | W/kg | Derived: 396 W/m² / 1.18 kg/m². Cell+glass only, no substrate, structure or harness. | derived from Azur datasheet | — | medium |
| BOL efficiencies of other flight cells | 28.4–32.2 | % | Spectrolab XTJ 29.5, XTJ-Prime 30.7, XTE-SF 32.2; Rocket Lab ZTJ 29.5, Z4J 31.3, IMMα 32.0; Azur 4G32-Adv 31.5; Azur silicon S32 16.8. BOL only. | NASA SST-SoA Ch. 3 Power, Table 3-1, https://www.nasa.gov/smallsat-institute/sst-soa/power-subsystems | 2026-05-07 | high |
| Silicon cell efficiency assumed by space-DC concepts | 22 | % | Both Google and Starcloud assume 22 % silicon BOL with 90 % packing/fill factor. | Google "Towards a future space-based, highly scalable AI infrastructure system design" (Suncatcher), https://services.google.com/fh/files/misc/suncatcher_paper.pdf ; Starcloud white paper (URL above) | Nov 2025; Sept 2024 | medium (assumption) |
| Thin silicon cell specific power (cell level) | >1000 | W/kg | Starcloud: silicon wafers <25 µm; claims they anneal radiation damage, no coverglass. Cell-level claim. | Starcloud white paper (URL above) | Sept 2024 | low (vendor claim) |
| Ultra-thin perovskite cell specific power (bare cell) | 20–30 | kW/kg | Bare-cell level; workshop warns not to compare with array values. | DOE IESO "2026 Space Photovoltaics Workshop: Findings and Participant Recommendations", https://www.energy.gov/documents/2026-ieso-space-photovoltaics-workshop | workshop 2026-06-02 | medium |
| III-V three-junction thin cell specific power (cell level) | >3 | kW/kg | MicroLink, AM0. | same DOE document | 2026 | medium |
| Space III-V CIC price | ~250–450 | $/W | vs ~0.28–0.39 $/W terrestrial Si cells; participants reported ~7 $/W for a Si space panel. | same DOE document | 2026 | medium |

### 2b. Arrays

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Typical flown array specific power (BOL) | ~30 | W/kg | Missions "strongly clustered around ~30 W/kg"; min 1, max ~200 W/kg in NASA dataset. | NASA SST-SoA Ch. 3 Power (URL above); DOE 2026 workshop Table 1 (URL above) | 2026-05-07; 2026 | high |
| Rigid deployed panels (smallsat products) | 30–90 (up to 121) | W/kg | E.g. SDL 84.5, NanoPower 60, MMA Hawk 121. Body-mounted 18–76. | NASA SST-SoA Ch. 3 Table 3-2 | 2026-05-07 | high |
| Flexible: Redwire ROSA | 100 | W/kg | Listed as 100 W/kg (1000 W unit). | NASA SST-SoA Ch. 3 Table 3-2 | 2026-05-07 | high |
| ROSA product range BOL (derived) | 71–124 | W/kg | Derived from Redwire table: Diamond 3.3 kW/36 kg = 92; Opal 5.3/42.7 = 124; Sapphire 12.9/160 = 81; Tanzanite 17.6/180 = 98; SunStone 28/331 = 85; Phenacite 37/521 = 71. | Redwire ROSA product page, https://rdw.com/product-archive/power/rosa/ | page © 2026 | high (inputs) / derived |
| iROSA (ISS) wing power | 20+ (EOL, 10 yr) | kW per wing | 8 wings > 160 kW combined. BOL ~28 kW class (SunStone row). | Redwire ROSA page (URL above) | © 2026 | high |
| Flexible: ExoTerra FOSA | 140 | W/kg | 150 W unit. | NASA SST-SoA Ch. 3 Table 3-2 | 2026-05-07 | medium |
| Best flown array areal power | ~258 | W/m² | SWOT: 8 kW / 31 m² at BOL. No public EOL array baseline found by the workshop. | DOE 2026 workshop Table 1 | 2026 | high |
| 2035 targets (not achieved) | >200 W/kg, >200 W/m² EOL, ≥70 % EOL retention, <10 $/W | — | Workshop participant targets. | DOE 2026 workshop | 2026 | high (as targets) |
| Starlink V2 mini array area | ~105 | m² | Google's estimate from photometric analysis (2 × ~52.5 m²). SpaceX has not published it. Spaceflight Now quotes "total surface area" 116 m² and 800 kg launch mass. | Suncatcher paper p.11–12 (URL above); Spaceflight Now, https://spaceflightnow.com/2023/02/26/spacex-unveils-first-batch-of-larger-upgraded-starlink-satellites/ | Nov 2025; 2023-02-26 | low–medium (estimates) |
| Starlink V2 mini power | ~28 | kW | Google estimate: 105 m² × 22 % × 1361 W/m² × 0.9 packing. Mass 575 kg (optimized). → ~49 W/kg of whole satellite (derived). | Suncatcher paper Table 1 | Nov 2025 | low (estimate) |
| Other satellites, power vs mass | Starlink v1 260 kg / 7 kW (est.); OneWeb 150 kg / 0.8 kW; Iridium 860 kg / 2 kW | kg, kW | Whole-satellite mass, not array mass. | Suncatcher paper Table 1 | Nov 2025 | medium |
| 5 GW concept array size | ~4 km × 4 km | — | 22 % Si, 90 % fill factor (Starcloud concept). | Starcloud white paper | Sept 2024 | low (concept) |

### 2c. Degradation

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| ISS P6 silicon array, measured Isc degradation | 0.15–0.45 | %/year | SAW 4B 0.15, SAW 2B 0.45; first 26 months (Dec 2000–Feb 2003). Short-circuit current on **silicon** arrays, not power of triple-junction arrays. | Gustafson & Kerslake, "ISS Solar Array Wing On-Orbit Electrical Performance Degradation Measured", https://ntrs.nasa.gov/api/citations/20050215410/downloads/20050215410.pdf | 2004 | medium (scope-limited) |
| Triple-junction radiation degradation | see 2a fluence table | — | Convert orbit + shielding → 1 MeV equivalent fluence (needs a radiation model, e.g. SPENVIS) and read efficiency from Azur table. | Azur datasheet | 2025 | high (method) |
| III-V EOL retention benchmark | ~75 % after proton, ~85 % after electron radiation | % of BOL | Benchmark cited by DOE workshop; LEO satellite design life 5–7 yr. | DOE 2026 workshop Table 1 | 2026 | medium |
| Degradation claim for space-DC arrays | 0.15 | %/year | Starcloud: "degradation rates of just 0.15 % per year have been demonstrated" (source not stated in text). | Starcloud white paper | Sept 2024 | low |

---

## 3. Batteries (eclipse storage)

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Li-ion cell specific energy (commercial) | 150–270 | Wh/kg | 18650 examples: LG MJ1 260, Sony VTC4 250, Panasonic NCR18650B 243, Samsung 25R 210. Lab designs 450–500. | NASA SST-SoA Ch. 3 Power, Table 3-4 (URL above) | 2026-05-07 | high |
| Li-ion space battery pack specific energy | 75–250 | Wh/kg | E.g. Saft VES16 91, ISISPACE 160, GomSpace BP8 177, EnduroSat 178, NPC KANON 250 (smallsat packs). | NASA SST-SoA Ch. 3 Table 3-5 | 2026-05-07 | high |
| Solid-state / next-gen | >400 (Saft SSB), >500 (Li-S); Solid Power 390–560 | Wh/kg | Development, not flight. | Saft, "VL10ES Cell and Battery Qualification Update", Space Power Workshop 2024, https://spw.aerospace.org/files/2024/07/1_ES1_C.-Ma_Presentation.pdf ; NASA SST-SoA Table 3-7 | Apr 2024; 2026 | medium |
| LEO depth of discharge (DoD) used in qualification | 20–30 | % | Saft real-time LEO cycling at 20–30 % DoD, 20 °C. | Saft SPW 2024 slides (URL above) | Apr 2024 | high |
| LEO cycles demonstrated (real time) | 22,000 (4 years) | cycles | At 20–30 % DoD, still running at time of slides. ~5,500 cycles/yr ≈ 15 eclipses/day. | Saft SPW 2024 slides | Apr 2024 | high |
| Li-ion cycle life (general range) | 2,000–70,000 | cycles | Depends strongly on DoD; 5–10 yr life. | NASA SST-SoA Ch. 3 Table 3-6 | 2026-05-07 | medium |
| Fleet heritage | 383 satellites with Saft Li-ion, 167 in LEO; >4.1 MWh in orbit | — | Context for maturity. | Saft SPW 2024 slides | Apr 2024 | high |
| Battery need in dawn-dusk SSO | small | — | Google and Starcloud both choose dawn-dusk SSO to avoid most eclipses and reduce batteries. Eclipse length vs season must come from the orbit model. | Suncatcher paper; Starcloud white paper | 2025; 2024 | high (as design choice) |

---

## 4. Radiators and thermal environment

### 4a. Physics and ideal fluxes

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Stefan–Boltzmann law | q = ε σ (T⁴ − T_sink⁴), σ = 5.670e-8 | W m⁻² K⁻⁴ | σ value as in NASA TM-2001-211222 eq. 1.5 and Starcloud. | NASA STEM (URL above); Starcloud white paper | 2001; 2024 | high |
| Ideal emission per radiating side, ε = 0.91 (derived) | 381 / 418 / 541 / 635 / 774 / 999 | W/m² | At 293 / 300 / 320 / 333 / 350 / 373 K, T_sink ≈ 3 K. Per side; a two-sided panel doubles it. | derived | — | high (arithmetic) |
| Net per side with warm sink (derived, ε = 0.91) | 300 K: 335 (T_sink 200 K), 216 (250 K), 53 (290 K); 350 K: 692 / 573 / 409 | W/m² | Shows why sink temperature matters. Sink range from MARVL (6.2–290 K). | derived; sink range from MARVL (below) | — | high (arithmetic) |
| Starcloud worked example | 633 | W/m² of panel | Panel at 20 °C, two-sided (2 × 385 W/m² at ε 0.92), minus sunlit-side absorption 123 W/m² (α 0.09 × 1366) and Earth load 14.5 W/m² (view factor 0.25, albedo 0.3). Inlet 35 °C / outlet 5 °C. | Starcloud white paper | Sept 2024 | medium (their assumptions) |
| Starcloud radiator surface assumptions | ε 0.92, α 0.09 | — | Cited from their ref. 21 (not opened). | Starcloud white paper | Sept 2024 | medium |

### 4b. Coatings

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Z-93P white paint (ISS radiator coating) solar absorptance α | ~0.13–0.17 (pre-exposure) | — | Rises with VUV/contamination: e.g. 0.154 → 0.208, 0.168 → 0.236 after VUV with Tefzel contamination. | de Groh et al., NASA/TM-1998-208500 (Z-93P and silvered Teflon durability for ISS), https://ntrs.nasa.gov/api/citations/19980234623/downloads/19980234623.pdf | 1998 | high |
| Z-93P thermal emittance ε | 0.911 | — | No significant change after ~3.8 ISS-equivalent years AO+VUV. | same (Table 11) | 1998 | high |
| Silvered Teflon (FEP) ε / α | ε 0.86 (uncoated), 0.81 (SiOx-coated); α ~0.06–0.07 | — | Second-surface mirror class: low α, lower ε. | same (Table 11 and AO-VUV tables) | 1998 | high |
| ISS radiator panel coating | Z-93 white | — | "Each panel has a white (Z-93) coating." | NASA "ISS Active Thermal Control System (ATCS) Overview", https://www.nasa.gov/wp-content/uploads/2021/02/473486main_iss_atcs_overview.pdf | c. 2006 (PDF mod. date) | high |
| Other films, BOL α | Ag-FEP/Inconel tapes 0.07–0.08; Thales OSR 0.08; ITO Ag-FEP 0.08–0.09 | — | Absorptance grows over mission. | NASA SST-SoA Ch. 7 Thermal Control, https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/ | 2026-05-07 | high |
| Space Station Freedom coating requirement | α 0.2 BOL / 0.3 EOL, ε 0.9 | — | Design margin values. | NASA NTRS search result (document not opened) | 1990s | low (snippet only) |

### 4c. Earth environment (LEO)

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Earth Bond albedo | 0.294 | — | Global average. Starcloud uses 0.30. | NASA Earth Fact Sheet (URL above) | 2024-11-15 | high |
| Earth effective blackbody temperature | 254 | K | → σT⁴ ≈ 236 W/m² (derived). | NASA Earth Fact Sheet | 2024-11-15 | high |
| Global-average OLR | 239 | W/m² | For S0 = 1367, albedo 0.30. | NASA TM-2001-211222 STEM, eq. 2.14 (URL above) | Oct 2001 | high |
| Orbit-averaged albedo / OLR, high inclination (60–110°, includes SSO) | albedo 0.21–0.23; OLR 227–235 (daytime), 211–223 (all data) | —, W/m² | From ERBE data, Table 2.2; albedo at solar zenith 0. Low incl.: 0.18 / 246; medium: 0.22 / 234. | NASA STEM Table 2.2 | Oct 2001 | high |
| Hot/cold extremes (short averaging) | albedo 0.06–0.50; OLR ~180–273 | —, W/m² | Mission-critical extremes, Table 2.3 (albedo-type extremes). Use for worst-case radiator sizing. | NASA STEM Table 2.3 | Oct 2001 | medium (table extraction partly garbled) |
| Effective radiator sink temperature, LEO | 6.2 – 290 | K | MARVL worst cases: LEO 500 km max plate sink 298 K (face to Earth at subsolar point); LEO 1100 km min 30 K (plate). Design range used: 6.2 K min, 290 K max. | Stark et al., "Modular Assembled Radiators for NEP VehicLes (MARVL)", NASA LaRC, https://ntrs.nasa.gov/api/citations/20250010635/downloads/MARVL%20ECI%20Continuation%20Review_STARK-V3.pdf | Sept 2025 | high |
| ISS ATCS radiator nodal sink temperature | 120 (cold) – 280 (hot) | K | ISS reference. | MARVL (above) | Sept 2025 | high |

### 4d. Real hardware (ISS) and radiator mass

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| ISS EATCS heat rejection | 70 (35 per loop) | kW | Two ammonia loops, 6 HRS radiator ORUs on 2 rotating wings. | NASA ISS ATCS Overview (URL above) | c. 2006 | high |
| ISS HRS radiator ORU | 23.3 × 3.4 m, 1122.6 kg, 8 panels | m, kg | Planform 79.2 m² → 14.2 kg/m² planform, 7.1 kg/m² of two-sided radiating area (derived). | same | c. 2006 | high |
| ISS HRS heat flux (derived) | ~147 per m² planform (~74 per m² radiating side) | W/m² | 70 kW / (6 × 79.2 m²). Radiators at ~2.8 °C ammonia supply set point — cold loop, so low flux. | derived from ATCS overview | — | high (arithmetic) |
| ISS photovoltaic radiator (PVR) | 14 kW, 740.7 kg, 3.12 × 13.6 m (7 panels) | kW, kg, m | → 330 W/m² planform, 165 W/m² per side, 17.5 kg/m² planform (derived). PVTCS averages 6 kW per orbit. | same | c. 2006 | high |
| ISS ammonia supply temperature | 2.8 (control range 2.2–6.1) | °C | EATCS set point 37 ± 2 °F. Ammonia freezes at -77 °C. | same | c. 2006 | high |
| ISS radiator arrays, total (NASA summary) | ~1300 m², ~125 kW, ~300 K fluid, ~7.0 kg/m² | — | Consistent with 6 HRS + 4 PVR counted two-sided: 1290 m², 126 kW, 7.5 kg/m² (derived check). | MARVL (above) | Sept 2025 | high |
| Next-gen radiator areal density targets | threshold ≤4.5; example with deployment 3.5 | kg/m² | MARVL for NEP, 550 K NaK loop. ISS state of the art ~7.0. | MARVL (above) | Sept 2025 | high (as targets) |
| Lightweight radiator literature range | 2–4 | kg/m² | NASA target range for carbon-fiber fins; foldable heat-pipe panels ~3 kg/m² (analysis, not flight). | NTRS / ANS / UNM results seen in search; not opened | various | low (snippet only) |
| Deployable radiator example (commercial) | Starcloud-2 "largest commercial deployable radiator" | — | No numbers public in sources opened. | SiliconANGLE (search snippet), https://siliconangle.com/2026/03/30/space-data-center-startup-starcloud-raises-170m-1-1b-valuation/ | 2026-03-30 | low |
| Suncatcher thermal design | no numbers | — | Paper says cooling by "heat pipes and radiators while operating at nominal temperatures"; thermal management listed as open challenge. | Suncatcher paper | Nov 2025 | high (that it gives none) |

### 4e. Chips and coolant loops

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| GPU thermal qualification temperature (NVIDIA H100 PCIe, 350 W) | GPU T_avg 87; HBM 95 | °C | Hardware slowdown 2 °C and shutdown 5 °C beyond the max operating point (T_limit offsets). PCIe card; SXM (700 W) limits not found. | NVIDIA "H100 PCIe GPU Product Brief" PB-11133-001_v02, https://openzeka.com/wp-content/uploads/2023/12/PB-11133-001_v01.pdf | 2022-11-30 | high (for PCIe) |
| H100 SXM max TDP | up to 700 | W | Configurable. | NVIDIA H100 page (search snippet), https://www.nvidia.com/en-us/data-center/h100/ | — | medium |
| Warm-water direct liquid cooling (terrestrial) | facility water 17 / 27–32 / 40–45 °C (ASHRAE W17 / W32 / W40 tiers); secondary loop up to 25 / 32–37 / 45–50 °C | °C | Example: 8× H200 server fed 45 °C water to cold plates. | Lenovo Press LP2018 "Lenovo Neptune Direct Water-Cooling Standards", https://lenovopress.lenovo.com/lp2018-lenovo-neptune-direct-water-cooling-standards | 2024-09-13 | high |
| Starcloud coolant loop | inlet 35, outlet 5, mean radiator 20 | °C | Their example sizing. | Starcloud white paper | Sept 2024 | medium |
| Implication (derived) | A coolant at 40–45 °C (313–318 K) gives ~495–528 W/m² per side to a 3 K sink with ε 0.91 vs ~300 W/m² for ISS-like ~275 K | — | Warmer loop → much smaller radiator. Chip-to-coolant ΔT budget not sourced. | derived | — | medium |

---

## 5. Power electronics and distribution

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Smallsat PMAD maximum efficiency | 85–99 | % | Catalogue maxima (e.g. Dragonfly 98, Pumpkin 99, ISIS 96, EnduroSat 89, Argotec 85; outlier 75). One "100 %" entry not usable. Partial-load efficiency lower. | NASA SST-SoA Ch. 3 Table 3-8 | 2026-05-07 | medium |
| Airbus ELEKTRO PPU (5 kW Hall-thruster PPU) | 20.5 kg, 94.5 %, 5 kW, 100 V bus | — | → ~244 W/kg (derived). Closest public high-power space converter datasheet found. | Airbus "ELEKTRO PPU NG1" datasheet, http://www.airbus.com/sites/default/files/2024-06/Datasheet%20ELEKTRO%20PPU%20NG1.pdf | 2024-06 | high |
| Airbus gridded-ion power module | 1.4 kW, >95 %, 2 kg/kW | — | → ~500 W/kg. | search snippet (Airbus media asset), https://mediaassets.airbus.com/pm_38_551_551608-6l7wpr1m77.pdf | — | low (snippet only) |
| JPL ASTRAEUS prototype | 1670 W/kg, >92 % | — | Sub-kW prototype. | search snippet, NTRS | — | low (snippet only) |
| HVDC distribution | recommended | — | Starcloud proposes HVDC lines array → compute; no voltage/mass numbers. Redwire ROSA supports 12 V to >300 V. | Starcloud white paper; Redwire ROSA page | 2024; 2026 | medium |

---

## Gaps and open questions

1. **Triple-junction array power degradation in LEO (%/yr):** no measured on-orbit value opened. Only ISS silicon Isc data (0.15–0.45 %/yr) and the Azur fluence table. Need an orbit-specific 1 MeV fluence (SPENVIS/AP9-AE9) for 500–650 km SSO.
2. **Silicon thin-cell array (Starcloud / Starlink-type) W/kg and W/m² at array level:** only cell-level claims (>1000 W/kg) and Google's Starlink estimate. No primary SpaceX data.
3. **Thin-film array-level W/kg (CIGS, perovskite, IMM):** only cell-level numbers and 2035 targets; no flown array value.
4. **Large-scale (100 kW–MW) power conditioning and HVDC mass (kg/kW) and cable mass:** not found. Smallsat and 5 kW PPU data only.
5. **GPU limits for SXM/Blackwell (700–1200 W) and TPU:** max junction temperature for SXM parts not found; Google gives no TPU thermal numbers.
6. **Chip-to-radiator temperature drop** (cold plate + pumped loop or heat pipe ΔT): not sourced; determines radiator temperature for a given junction limit.
7. **Flight-proven deployable radiator areal mass below ISS (~7 kg/m² two-sided):** only targets/analyses (2–4.5 kg/m²). Starcloud-2 radiator specs unpublished.
8. **Battery pack Wh/kg for large (multi-kWh) LEO batteries** and DoD-vs-cycle-life curve: smallsat packs and Saft real-time data only; the 60,000 cycles at 20 % DoD (Saft VES180 datasheet) was seen only in a snippet.
9. **Solar constant choice:** sources range 1361 (modern TSIS/SORCE) to 1366–1367 (ECSS, WRC, datasheets). Decide one value and scale datasheet efficiencies accordingly.
10. **Radiator-panel sunlight geometry in dawn-dusk SSO:** Starcloud assumes one side sunlit; edge-on design could avoid the ~123 W/m² solar load. Needs the geometry model.
11. **Coating degradation over 5+ years** at SSO altitudes (AO lower than ISS, UV similar): only ISS-oriented ground tests.
