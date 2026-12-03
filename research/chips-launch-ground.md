# Eclipsa — Phase 1 research: chips in space, launch cost, ground data center baseline

Compiled 2026-12-03. Scope: (1) radiation environment in LEO / sun-synchronous orbit (SSO) and how commercial AI chips tolerate it, (2) power, mass and efficiency of modern accelerators, (3) launch cost to LEO, (4) the terrestrial data center baseline used for comparison.

Every number below comes from a source that was opened or appeared in a search result during this research. **Notes tags:**
- **MEASURED**: observed in flight, a test or real-world statistics.
- **SPEC**: a manufacturer or vendor specification or list price.
- **MODEL**: the output of a simulation or environment model.
- **PROJECTION**: a forecast or future assumption.
- **DERIVED**: our own arithmetic on cited numbers. The calculation is shown.

**Confidence ratings:**
- **High**: we read the primary source.
- **Medium**: the number comes from secondary coverage or a search-result summary of the primary source.
- **Low**: the number comes from a single secondary source, or the sources conflict.

Units: 1 Gy = 100 rad; 1 krad = 1,000 rad. "n.d." = no date seen.

---

## 1. Radiation in LEO and chip tolerance

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Modelled TID, dawn-dusk SSO, ~10 mm Al-equivalent shielding | ~150 | rad(Si)/yr | MODEL. Suncatcher design orbit: dawn-dusk SSO, mean altitude 650 km. | Google Research, "Towards a future space-based, highly scalable AI infrastructure system design", arXiv 2511.19468 — https://arxiv.org/html/2511.19468v1 | 2025-11 | High |
| Suncatcher 5-year TID requirement | ~750 | rad(Si) | MODEL/DERIVED in paper (5 × 150) | same as above | 2025-11 | High |
| **Measured** TID inside a smallsat, ~480 km polar SSO (NuSat-7, 476/490 km, 97.34°), effective shielding 2.9 mm Al | 15.1–19 Gy in 1,100 d → **~500–630 rad/yr** | rad(Si)/yr | MEASURED (Gy over 1,100 days). The per-year rate is DERIVED: 1,510–1,900 rad ÷ 3.01 yr. Low end = measured minimum; high end = fading-corrected maximum. | Finazzi et al., "Total Ionizing Dose Measurements in Small Satellites in LEO using LabOSat-01", arXiv 2503.09520 — https://arxiv.org/pdf/2503.09520 | 2025-03-12 | High |
| Same, effective shielding 4.4 mm Al | 6.3–8.4 Gy / 1,100 d → **~210–280 rad/yr** | rad(Si)/yr | MEASURED + DERIVED as above | same as above | 2025-03-12 | High |
| Same, effective shielding 5.7 mm Al | 3.9–6.0 Gy / 1,100 d → **~130–200 rad/yr** | rad(Si)/yr | MEASURED + DERIVED. The effective shielding was inferred by the authors with SPENVIS/SHIELDOSE-2. | same as above | 2025-03-12 | High |
| TID in SSO (567 km, ~97.7°), 4 mm Al | < 1 | krad(Si)/yr | MODEL (SPENVIS, AP8-min/AE8-max, 6-yr mission normalised per year). The paper also says SSO TID is "bounded to low tens of krad(Si) over multi-year" lifetimes. | Dijks et al., "Comparative Investigation of Radiation-Driven Failure Mechanisms in Photonic-Electronic Optical Communication Terminals Across Earth Orbits", IEEE Access 14 (2026) — https://repository.tudelft.nl/file/File_981d14e1-3ee5-4c5b-a18d-528770142111 (DOI 10.1109/ACCESS.2026.3690234) | 2026 | High |
| TID in their "LEO" case (worst-case low-altitude, high-inclination orbit), 4 mm Al | 1–10 | krad(Si)/yr | MODEL. The exact altitude of this case is in Table 2, which is an image and could not be extracted. Do not use it for SSO. | same as above | 2026 | Medium |
| Rule of thumb, LEO small spacecraft | "usually less than 1 krad/year" | krad/yr | MODEL (AE8), "below ~900 km". This is why most LEO smallsats fly no extra shielding beyond the aluminium structure. | NASA, "RADSET — Radiation Shielding Evaluation Payload" (AIAA SciTech 2025 slides), NTRS 20240016296 — https://ntrs.nasa.gov/api/citations/20240016296/downloads/RADSET_SciTech25_PayloadDev_EXPREV.pdf | 2024/2025 | High |
| South Atlantic Anomaly (SAA) | Majority of memory upsets on ESA Swarm OBCs geolocated in SAA | qualitative | MEASURED. Covers 3,327 days of 3 memory components per satellite. The observed rate was lower than worst-case pre-flight estimates. A second contribution came from GCR heavy ions. No percentage given. | ESA, "Swarm vs. space radiation – the first 10 years" — https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Swarm_vs._space_radiation_the_first_10_years | 2024-12-10 | High |
| SAA mechanism | Inner belt dips to low altitude over South Atlantic; drifting westward | qualitative | The SAA is the main trapped-proton source in LEO. AP9 captures its spatial distribution better than AP8. | Dijks et al. 2026 (above) | 2026 | High |
| Google TPU v6e (Trillium) proton test — beam | 67 | MeV protons | MEASURED. 2 pA–1 nA (~2 rad/min to ~1 krad/min). | Suncatcher paper (above) | 2025-11 | High |
| TPU v6e: max dose tested without hard failure | 15 | krad(Si) | MEASURED. One chip. Compute and end-to-end ML tests ran correctly up to this dose. | Suncatcher paper (above) | 2025-11 | High |
| TPU v6e HBM: onset of irregularities | 2 | krad(Si) | MEASURED. About 2.7× the 750 rad 5-year requirement. HBM is the most TID-sensitive subsystem. | Suncatcher paper (above) | 2025-11 | High |
| TPU v6e HBM uncorrectable ECC (UECC) events | ~1 per 50 rad (characteristic ~44 rad/event, 203 events) | rad/event | MEASURED. Cross-section ~2×10⁻⁹ cm²/chip. | Suncatcher paper (above) | 2025-11 | High |
| TPU v6e core logic / on-chip SRAM SEE | ~1 per 150 rad | rad/event | MEASURED. Cross-section ~7×10⁻¹⁰ cm²/chip. | Suncatcher paper (above) | 2025-11 | High |
| TPU v6e SEFI (system crash) | ~1 per 5 krad | per chip | MEASURED. Cross-section ~2×10⁻¹¹ cm²/chip. Host CPU 1 per 450 rad, host RAM 1 per 400 rad. | Suncatcher paper (above) | 2025-11 | High |
| SEE event rate in orbit (TPU v6e), DERIVED | at 150 rad/yr: ~3 HBM UECC/yr, ~1 logic SEE/yr, ~0.03 SEFI/yr per chip | events/chip/yr | DERIVED: 150 rad/yr ÷ rad-per-event from the rows above. Valid only under Suncatcher's 10 mm Al assumption. | DERIVED from Suncatcher paper | — | Medium |
| Shielding mass rule of thumb (Starcloud) | 1 | kg shielding per kW of compute | PROJECTION/assumption. Starcloud argues shielding mass per compute falls with larger containers, because area scales slower than volume. | Lumen Orbit / Starcloud, "Why we should train AI in space" White Paper v1.03 — https://starcloudinc.github.io/wp.pdf | 2024-09 | High (that it is their assumption) |
| Areal density conversion | 1 g/cm² Al = 3.7 mm Al | — | Standard baseline used for preliminary radiation assessments | Dijks et al. 2026 (above) | 2026 | High |
| First data-center GPU in orbit (Starcloud-1) | 1 × Nvidia H100 on a ~60 kg satellite | — | MEASURED/fact. Launched on Falcon 9 on 2025-11-02. It trained nanoGPT and ran Gemma inference in orbit. Still operating at 1 year according to search coverage. Planned altitude ~350 km (IEEE Spectrum, pre-launch). **No radiation data published.** | GeekWire — https://www.geekwire.com/2025/starcloud-power-training-ai-space/ ; Data Center Frontier — https://datacenterfrontier.com/site-selection/article/55337494/starcloud-launches-orbital-ai-data-center-with-nvidia-h100-gpu ; IEEE Spectrum — https://spectrum.ieee.org/nvidia-h100-space | 2025-11 | Medium |

---

## 2. Compute hardware: power, mass, efficiency, lifetime

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Nvidia H100 SXM max TDP | 700 | W | SPEC ("up to 700 W, configurable"). The H100 NVL (PCIe) is 350–400 W. | NVIDIA H100 product page — https://www.nvidia.com/en-us/data-center/h100/ | n.d. (accessed 2026-12-03) | High |
| H100 SXM BF16 tensor | 1,979 (sparse) / ~989 (dense) | TFLOPS | SPEC. NVIDIA lists the sparse figure. Dense = half (DERIVED; NVIDIA's NVL72 page uses the same 2:1 convention). | same as above | n.d. | High |
| H100 SXM BF16 efficiency, chip only | ~1.41 | TFLOPS/W (dense BF16) | DERIVED: 989 / 700. Excludes host, network and cooling. | DERIVED | — | Medium |
| DGX H100 (8 × H100) system power | 10.2 | kW max | SPEC. 6 × 3.3 kW PSUs (4+2 redundancy). | NVIDIA DGX SuperPOD design guide / DGX H100 user guide — https://docs.nvidia.com/dgx/dgxh100-user-guide/introduction-to-dgxh100.html | n.d. | Medium (seen via search summary) |
| DGX H100 system mass | 130.45 | kg | SPEC (287.6 lb max). Packaged: 170.45 kg. | same as above | n.d. | Medium |
| DGX H100 mass per kW, DERIVED | ~12.8 | kg/kW | DERIVED: 130.45 / 10.2. Terrestrial chassis, not flight hardware. | DERIVED | — | Medium |
| DGX H100 system efficiency, DERIVED | ~0.78 | TFLOPS/W (dense BF16) | DERIVED: 8 × 989 / 10,200 W | DERIVED | — | Medium |
| Nvidia B200 (HGX) TDP | 1,000 | W | SPEC (Lenovo HGX B200 guide). The "1,200 W full-spec B200" figure rests only on TweakTown, so it is not used. | Lenovo Press LP2226 — https://lenovopress.lenovo.com/LP2226 | n.d. | Medium |
| DGX B200 (8 × B200) system power | ~14.3 | kW max | SPEC | NVIDIA DGX B200 user guide — https://docs.nvidia.com/dgx/dgxb200-user-guide/introduction-to-dgxb200.html | n.d. | Medium |
| DGX B200 system mass | 142.4 | kg | SPEC (313.9 lb, 10U) | same as above | n.d. | Medium |
| DGX B200 mass per kW, DERIVED | ~10.0 | kg/kW | DERIVED: 142.4 / 14.3 | DERIVED | — | Medium |
| GB200 NVL72 rack: GPUs | 72 Blackwell GPUs (+36 Grace CPUs) | — | SPEC | NVIDIA GB200 NVL72 page — https://www.nvidia.com/en-us/data-center/gb200-nvl72/ | n.d. | High |
| GB200 NVL72 BF16 tensor | 360 (sparse) / 180 (dense) | PFLOPS | SPEC. FP8: 720/360. NVFP4: 1,440/720. HBM3E: 13.4 TB. | same as above | n.d. | High |
| GB200 NVL72 rack power | ~120 | kW | SPEC. Vendor range: NVIDIA ~120 kW; Supermicro 125–135 kW operating; HPE 132 kW nominal (~192 kW peak design). Liquid cooled. | NVIDIA DGX GB200 docs — https://docs.nvidia.com/dgx/dgxgb200-user-guide/hardware.html ; Supermicro datasheet — https://www.supermicro.com/datasheet/datasheet_SuperCluster_GB200_NVL72.pdf ; HPE — https://www.hpe.com/int/en/collaterals/collateral.a50009224enw.html | n.d. | Medium |
| GB200 NVL72 rack mass | ~1,360 | kg | Range 1.36 t (TechRadar citing ServeTheHome) to ~1.47 t (HPE, 3,245 lb fully loaded). No official NVIDIA figure seen. | TechRadar — https://www.techradar.com/pro/this-is-what-nvidias-exaflop-supercomputer-in-a-rack-looks-like-the-dgx-gb200-nvl72-tower-most-likely-uses-48v-25ka-to-deliver-a-staggering-1440-petaflops-could-cost-millions ; HPE (above) | 2024 | Low–Medium |
| GB200 NVL72 mass per kW, DERIVED | ~11–12 | kg/kW | DERIVED: 1,360–1,470 kg / 120–132 kW | DERIVED | — | Low |
| GB200 NVL72 rack efficiency, DERIVED | ~1.5 | TFLOPS/W (dense BF16) | DERIVED: 180 PFLOPS / 120 kW. About 1.36 TFLOPS/W at 132 kW. | DERIVED | — | Medium |
| Google TPU v6e (Trillium) per chip | 918 | TFLOPS (BF16 peak) | SPEC. 32 GB HBM per chip. **Per-chip power is not published.** | Google Cloud TPU v6e docs — https://docs.cloud.google.com/tpu/docs/v6e | n.d. | High |
| Google TPU v7 (Ironwood) per chip | 4,614 | TFLOPS (FP8 peak) | SPEC. Google claims 2× perf/W vs Trillium (peak FP8 per W of TDP). TDP not published. FP8 is not comparable with BF16 figures. | Google blog, "Ironwood: The first Google TPU for the age of inference" — https://blog.google/products/google-cloud/ironwood-tpu-age-of-inference/ | 2025-04 | Medium |
| Reference satellite bus (Starlink v2 mini) | 575 kg, ~28 kW, ~105 m² solar, 5-yr life | kg, kW | Suncatcher's estimate of a mass-optimised power satellite (~20.5 kg/kW, DERIVED). Other buses in the paper: Starlink v1 260 kg / ~7 kW; OneWeb 150 kg / ~0.8 kW; Iridium 860 kg / ~2 kW. | Suncatcher paper — https://arxiv.org/html/2511.19468v1 | 2025-11 | Medium (paper's own estimate) |
| Solar assumptions in Suncatcher | 22% efficiency, 1.361 kW/m², 90% packing | — | MODEL. Up to 8× the annual solar energy of a mid-latitude ground panel in suitable orbits. | same as above | 2025-11 | High |
| Solar assumptions in Starcloud | >95% capacity factor; ~40% higher peak irradiance; >5× energy of the same array on Earth; thin-film cells >1,000 W/kg; cell material $0.03/W; degradation 0.15%/yr | — | PROJECTION/claims | Starcloud White Paper v1.03 — https://starcloudinc.github.io/wp.pdf | 2024-09 | High (as their claim) |
| Radiator rule of thumb (Starcloud) | ~838 W/m² from a 1 m × 1 m black plate at 20 °C radiating from both sides | W/m² | MODEL (Stefan-Boltzmann, ignores Earth/Sun input; the paper then subtracts albedo/IR terms) | same as above | 2024-09 | High |
| Hardware depreciation life (hyperscalers) | ~6 | years | Microsoft, Alphabet: 6 yr; Meta: 5.5 yr; Amazon: conflicting (5 yr per 2024 10-K vs "5–6 yr" in 2026 shareholder letter); neoclouds: Lambda 5, Nebius 4. Accounting life, not physical failure. | Fortune — https://fortune.com/2026/04/15/data-centers-hyperscalers-spending-billions-on-hardware-thats-worthless-in-3-years/ ; SiliconANGLE — https://siliconangle.com/2025/11/22/resetting-gpu-depreciation-ai-factories-bend-dont-break-useful-life-assumptions/ | 2025-11 / 2026-04 | Medium (Low for Amazon) |
| Design life assumed for orbital compute | 5 yr (Suncatcher); compute swapped modularly, power/cooling infrastructure ~15 yr (Starcloud, by analogy to ISS) | years | PROJECTION | Suncatcher paper; Starcloud white paper (above) | 2025-11 / 2024-09 | High (as assumptions) |
| GPU failure rate in a large ground cluster | 419 unexpected interruptions in 54 days on 16,384 H100s (~1 per 3 h); 30.1% faulty GPU, 17.2% HBM3 | — | MEASURED (Meta Llama 3 405B training). DERIVED, rough: (148 + 72) GPU/HBM interruptions ÷ 16,384 GPUs × 365/54 ≈ 9% of GPUs per year cause an interruption. | Tom's Hardware summary of Meta's Llama 3 paper — https://www.tomshardware.com/tech-industry/artificial-intelligence/faulty-nvidia-h100-gpus-and-hbm3-memory-caused-half-of-the-failures-during-llama-3-training-one-failure-every-three-hours-for-metas-16384-gpu-training-cluster | 2024-07 | Medium |

---

## 3. Launch cost to LEO

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Falcon 9 list price (standard, reusable) | 74 (2026); ~70 (2025) | $M per launch | SPEC. The 2026 standard plan covers up to 5.5 t to GTO. Sources give the 2025 figure as $69.75–70M. The SpaceX Capabilities PDF returned 404 when fetched. | Spaceflight Now — https://spaceflightnow.com/2026/02/24/live-coverage-spacex-to-launch-29-starlink-satellites-on-falcon-9-rocket-from-cape-canaveral-8/ | 2026-02-24 | Medium |
| Falcon 9 LEO capacity, expendable | 22,800 | kg | SPEC | SpaceX vehicle page (via search) — https://www.spacex.com/vehicles/falcon-9/ | n.d. | Medium |
| Falcon 9 LEO capacity, reusable | ~17,500 | kg | Secondary estimate | Payload Space — https://payloadspace.com/underutilized-capacity-on-dedicated-customer-falcon-9-rides-payload-research/ | n.d. | Medium |
| Falcon 9 $/kg, 2018 advertised | 2,720 | $/kg | DERIVED in the paper: $62M / 22,800 kg (expendable capacity, so a lower bound) | H. W. Jones (NASA Ames), "The Recent Large Reduction in Space Launch Cost", ICES-2018-81 — https://ntrs.nasa.gov/api/citations/20200001093/downloads/20200001093.pdf | 2018-07 | Medium |
| Falcon 9 $/kg, current reusable (Suncatcher reference) | 3,600 | $/kg | Reference price used in the Suncatcher paper | Suncatcher paper — https://arxiv.org/html/2511.19468v1 | 2025-11 | High |
| Falcon 9 $/kg, 2026 list ÷ reusable capacity | ~4,200 | $/kg | DERIVED: $74M / 17,500 kg. Assumes the full capacity can be used. | DERIVED | — | Medium |
| SpaceX rideshare (Transporter, SSO) | 6,500 | $/kg | SPEC as of 2023 (raised from $5,500/kg, +18%). Earlier history: $5,000/kg (200 kg for $1M) → $5,500 → $6,500. | Payload Space, "SpaceX increases rideshare prices" — https://payloadspace.com/spacex-increases-rideshare-prices | 2023-03-01 | High |
| SpaceX rideshare, 2026 | $350k for first 50 kg + 7,000 $/kg beyond | $ / $/kg | Secondary report. An older indexed version of spacex.com/rideshare showed $300k/50 kg + $6,000/kg. The live page did not render for fetching. | NewSpace Economy, "SpaceX rideshare pricing as of February 2026" — https://newspaceeconomy.ca/2026/02/27/spacex-rideshare-pricing-as-of-february-2026-what-it-costs-whats-included-and-how-buyers-budget-a-mission.md | 2026-02-27 | Low–Medium |
| Falcon Heavy price | 90 | $M | SPEC as of 2020 ("plus range and payload specific costs"). A $97M figure circulates but was not confirmed. | AIAA Vehicle Guide — https://www.aiaa.org/vehicle-guide/vehicles/falcon | 2020 | Medium |
| Falcon Heavy LEO capacity (expendable) | ~63,800 | kg | SPEC | Business Insider Japan (via search) — https://www.businessinsider.jp/post-161901 | 2018 | Medium |
| Falcon Heavy $/kg | ~1,400 (DERIVED $90M / 63.8 t, fully expendable); ~1,800 (Suncatcher) | $/kg | Use 1,800 as the realistic figure. 1,400 is a floor for a fully expendable vehicle. | Suncatcher paper (above); DERIVED | 2025-11 | Medium |
| Space Shuttle $/kg (historical) | 54,500 | $/kg | DERIVED in paper: ~$1.5B / 27,500 kg | Jones 2018 (above) | 2018-07 | Medium |
| Falcon 1 $/kg (historical) | ≳ 30,000 | $/kg (inflation-adjusted) | MEASURED/historical | Suncatcher paper | 2025-11 | High |
| Launch learning rate | ~20% (18–24%) | price drop per doubling of cumulative mass launched | MODEL fitted to SpaceX history | Suncatcher paper | 2025-11 | High |
| **Projection**: < $200/kg | by ~2035 | $/kg | PROJECTION. Requires ~370,000 t more cumulative mass, ~1,800 Starship launches (200 t each), i.e. ~180 launches/yr. A ~70% lower launch rate gives ~$300/kg by the mid-2030s. | Suncatcher paper | 2025-11 | High (as projection) |
| **Projection**: Starship cost per kg vs reuse | ~460 (no reuse); ≲ 60 (10× reuse); ≲ 15 (100× reuse); 38 (100× reuse with 15% refurbishment); propellant floor ~8 | $/kg (cost to SpaceX) | PROJECTION. With up to 75% SpaceX margin, still < $250/kg at 10× reuse. | Suncatcher paper | 2025-11 | High (as projection) |
| **Projection**: Starcloud launch assumption | ~$5M per launch, 100 t to LEO/SSO → ~30 $/kg; "as low as" 10 $/kg suggested | $/kg | PROJECTION. Much more optimistic than Suncatcher. | Starcloud White Paper v1.03 — https://starcloudinc.github.io/wp.pdf | 2024-09 | High (as their claim) |
| Starship status (latest seen) | Flight 15, 2026-11-13: V3 booster; Ship reached orbit (~275 km) and deployed 26 Starlink V3 satellites; booster catch aborted (splashdown) | — | MEASURED. Second Starship flight to LEO. First V3 flight was Flight 12 (May 2026). No commercial price list exists yet. | Space.com — https://www.space.com/space-exploration/launches-spacecraft/spacex-starship-flight-15-chopsticks-double-catch-super-heavy-ship ; TechCrunch — https://techcrunch.com/2026/05/22/spacex-launches-starship-v3-for-the-first-time-but-loses-booster-on-return/ | 2026-11-13 | High |
| Launched-power price at $3,600/kg vs $200/kg (Starlink v2 mini class) | 14,700 vs 810 | $/kW/yr (5-yr amortisation) | DERIVED in paper. Range across buses at $200/kg: $810–7,500/kW/yr. At $300/kg: ~$1,200/kW/yr. | Suncatcher paper | 2025-11 | High |

---

## 4. Ground data center baseline

| Parameter | Value | Unit | Range / notes | Source (title + URL) | Source date | Confidence |
|---|---|---|---|---|---|---|
| Greenfield DC construction cost (shell + power + cooling, **excludes chips/GPUs**) | 17.6 | $M per MW | SPEC/survey (Cushman & Wakefield 2026 Data Center Development Cost Guide, US + Canada). Range $8.9–23.3M/MW. +21% per MW since the Q4 2024 edition. Power infrastructure is ~21% of cost. | IREI summary — https://irei.com/news/cushman-wakefield-releases-2026-data-center-development-cost-guide-citing-21-rise-in-per-mw-construction-costs/ ; guide page — https://www.cushmanwakefield.com/en/united-states/insights/data-center-development-cost-guide | 2026 | Medium |
| Powered land, primary US markets | 584,000 | $ per MW | 2026 year-to-date average | same as above | 2026 | Medium |
| All-in AI "factory" cost incl. compute | 50–60 | $B per GW (= $50–60M/MW) | Spoken estimate by Nvidia CEO (FQ2 FY2026 call). Later: ~$50B/GW (GTC Berlin), with Nvidia content "40+ $B per GW" (Oct 2026). Bernstein: ~$35B/GW. Not audited. | Investing.com — https://www.investing.com/news/stock-market-news/how-much-does-a-gw-of-data-center-capacity-actually-cost-4314046 ; FourWeekMBA — https://fourweekmba.com/ai-huang-says-nvidia-now-sells-over-40b-of-gear-per-gigawatt/ | 2025–2026 | Low–Medium |
| Independent 1 GW comparison (McCalip model) | Terrestrial ~16 vs orbital ~51 | $B over 5 yr (incl. build + ops) | MODEL. Orbital ≈ 3× terrestrial in the best case. Assumes ~4,300 satellites, ~30,000 t total, ~240–250 kW per satellite. | IEEE Spectrum, "How Stupid Would It Be to Put Data Centers in Space?" — https://spectrum.ieee.org/orbital-data-centers-2675284872 | 2026-02-26 | High (as model) |
| Starcloud 40 MW / 10 yr comparison | Terrestrial $167M vs space $8.2M | $ (energy, cooling, backup, water, shielding only) | PROJECTION. Excludes compute hardware and buildings ("approximately equivalent"). Terrestrial energy at $0.04/kWh. | Starcloud White Paper v1.03 — https://starcloudinc.github.io/wp.pdf | 2024-09 | High (as claim) |
| US industrial electricity price | 8.62 | ¢/kWh (= ~$86/MWh) | MEASURED, 2025 annual average (EIA EPM Table 5.3, preliminary). December 2025 monthly: 8.53¢. | EIA, "Electricity explained: prices" — https://www.eia.gov/energyexplained/electricity/prices-and-factors-affecting-prices.php | 2026-02 | Medium |
| EU non-household electricity price | ~0.190 | €/kWh (= ~€190/MWh) | MEASURED, H1 2025 EU average (€19.02–19.03 per 100 kWh). Range: Finland €0.0804 to Ireland €0.2726. Incl. non-recoverable taxes. | Eurostat, "Electricity price statistics" — https://ec.europa.eu/eurostat/statistics-explained/index.php/Electricity_price_statistics | 2025-10 | Medium |
| Power price range used by Suncatcher (US ML DCs) | 0.06–0.25 | $/kWh | Assumption. Gives an annual power spend of ~$570–3,000 per kW per year with PUE 1.09–1.4. | Suncatcher paper — https://arxiv.org/html/2511.19468v1 | 2025-11 | High |
| PUE, global average | 1.54 (2025 survey); 1.52 (2026 survey) | — | MEASURED (survey). Flat since ~2018–2019. 73% of reported sites in Latin America and MEA are above 1.5. | Uptime Institute Global Data Center Survey 2025 — https://intelligence.uptimeinstitute.com/resource/uptime-institute-global-data-center-survey-2025 ; mgrid summary — https://mgrid.org/2025/10/01/uptime-institute-data-center-pue-stagnation-2025-liquid-cooling/ | 2025-07 / 2026 | Medium |
| PUE, best-in-class fleet | 1.09 (Google, 2025); 1.17 (Microsoft, secondary) | — | MEASURED (self-reported). Google 2026 Environmental Report (11th, covering 2025). | Google 2026 Environmental Report blog — https://blog.google/company-news/outreach-and-initiatives/sustainability/2026-environmental-report/ ; DCD — https://www.datacenterdynamics.com/en/news/googles-electricity-use-grew-37-percent-in-2025-largest-annual-rise-to-date/ | 2026-06-30 | Medium |
| WUE (on-site water) | Amazon AWS 0.12; Meta 0.19 (2024); Microsoft 0.27 (FY2025); "industry average" 0.84 | L/kWh | MEASURED, self-reported. 0.84 is Amazon's claim, not an independent benchmark. Reported site range 0.1–9.0 L/kWh. Google publishes no WUE. Off-site (power plant) water is excluded. | CIO / Network World on Amazon — https://www.networkworld.com/article/4184250/amazon-claims-its-data-centers-are-7x-more-water-efficient-than-the-industry-average.html ; Data Center Knowledge — https://www.datacenterknowledge.com/cooling/data-center-water-use-from-efficiency-metrics-to-real-world-resilience | 2026 | Low–Medium |
| Starcloud water assumption | 0.5 L/kWh → 1.7 Mt over 10 yr for 40 MW | L/kWh | Assumption | Starcloud White Paper | 2024-09 | High (as claim) |
| Grid connection wait for large **loads** (N. Virginia) | 4–7 | years | MEASURED/utility statement (Dominion, for loads > 100 MW). Yale Clean Energy Forum (Nov 2025) gives 3–5 years to energise new large campuses. | Data Center Knowledge — https://datacenterknowledge.com/energy-power-supply/data-centers-face-seven-year-wait-for-power-hookups-in-virginia ; Yale — https://cleanenergyforum.yale.edu/2025/11/12/data-centers-want-power-regulators-say-wait | 2024-08 / 2025-11 | Medium |
| Grid connection wait, European hubs | up to 7–10 | years | IEA via The Register: Frankfurt, London, Amsterdam, Paris, Dublin "as much as a decade". AWS reports up to 7 years. Dublin: de facto moratorium to 2028, now a conditional framework. Denmark and Norway paused new requests (2026). | The Register — https://www.theregister.com/2026/02/03/amazon_power_europe/ ; Ember, "Grids for data centres in Europe" — https://ember-energy.org/app/uploads/2025/06/Grids-for-data-centres-in-Europe.pdf ; Tom's Hardware (Denmark) — https://www.tomshardware.com/tech-industry/artificial-intelligence/denmark-presses-pause-on-new-data-center-grid-connections-as-total-requests-hit-60-gw-nordic-nation-is-the-latest-to-put-the-brakes-on-ai-buildouts | 2025–2026 | Medium |
| US **generator** interconnection time (context, not DC load) | 55 (built 2024); 61 (built 2025) | months, request → commercial operation (median) | MEASURED. 36 months in 2015, 22 months in 2008. This is the time for new power plants to connect, not for data-centre loads. It constrains new supply for DCs. | LBNL "Queued Up" 2025 — https://emp.lbl.gov/sites/default/files/2025-12/Queued%20Up%202025%20Edition%20-%2012.15.2025.pdf ; 2026 ed. — https://emp.lbl.gov/publications/queued-2026-edition-characteristics | 2025-12 / 2026-06 | Medium |
| Global DC electricity demand | 415 (2024, ~1.5% of world); → ~945 (2030 Base Case) | TWh | MEASURED estimate (2024) + PROJECTION (2030). ~12%/yr growth since 2017. US DCs ≈ half of US demand growth to 2030. | IEA, "Energy and AI" executive summary — https://www.iea.org/reports/energy-and-ai/executive-summary | 2025 | High |
| Global DC electricity demand (update) | 485 (2025) → 950 (2030) | TWh | MEASURED estimate + PROJECTION | IEA, "Key Questions on Energy and AI" — https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary | 2026 | High |
| US DC electricity | 176 TWh (2023, 4.4% of US) → 325–580 TWh (2028, 6.7–12%) | TWh | MEASURED (2023) + PROJECTION (2028). From 58 TWh in 2014. An LBNL 2025 update exists but was not checked. | LBNL, "2024 United States Data Center Energy Usage Report" — https://eta-publications.lbl.gov/publications/2024-lbnl-data-center-energy-usage-report ; DOE release — https://www.energy.gov/articles/doe-releases-new-report-evaluating-increase-electricity-demand-data-centers | 2024-12 | Medium |
| Annual energy cost per kW of IT load, DERIVED | US: ~1,160 (PUE 1.54) / ~820 (PUE 1.09); EU: ~2,560 € (PUE 1.54) / ~1,810 € (PUE 1.09) | $ or € per kW_IT per yr | DERIVED: 8,760 h × price × PUE, using EIA 8.62 ¢/kWh and Eurostat €0.190/kWh. Comparable with Suncatcher's $570–3,000/kW/yr. | DERIVED | — | Medium |

---

## Gaps and open questions

1. **Dose-depth curve (mm Al → krad/yr) for 500–650 km SSO.** We have only scattered points:
   - ~150 rad/yr at 10 mm (modelled)
   - <1 krad/yr at 4 mm (modelled)
   - ~130–630 rad/yr at 2.9–5.7 mm (measured, ~480 km)

   The NASA Minow COSPAR 2024 slides (https://ntrs.nasa.gov/api/citations/20240008413/downloads/Minow%20-%20COSPAR%202024%20-%20Radiation%20-%20final.pdf) contain such curves for 400/600/800 km and 35/60/98° inclination, but only as plots; we did not read values off them. **Action:** run SPENVIS (AE8/AP8 or AE9/AP9 + SHIELDOSE-2) ourselves for 550 and 650 km dawn-dusk SSO at 1, 2, 4 and 10 mm Al.
2. **Thin-shield dose (≤ 1 mm Al).** No sourced value. Trapped electrons dominate there, so dose rises steeply.
3. **Fraction of single-event upsets caused by the SAA.** Only qualitative evidence (Swarm: "majority"). The Swarm RADECS 2024 paper or the Sentinel-2 SRAM data could give a number.
4. **Starcloud-1 in-orbit radiation and error data.** Not published. Orbit is ~350 km per pre-launch coverage, so not representative of 650 km SSO.
5. **TPU power per chip (v6e, v7).** Google publishes no TDP, so TPU FLOPS/W cannot be derived. Compare chips only within the same precision (BF16 dense vs FP8) and sparsity convention.
6. **Per-accelerator mass (kg per GPU/TPU module).** We only have system and rack masses (10–13 kg/kW for ground hardware). Flight-optimised mass per kW is unknown. Suncatcher's Starlink v2 mini analogy is ~20.5 kg/kW for the whole satellite.
7. **SEE rates for Nvidia GPUs / HBM3E in proton beams.** Only the Suncatcher TPU v6e data is public in this search.
8. **Current Falcon Heavy list price.** The $97M figure is unconfirmed; the $90M figure is from 2020.
9. **Starship payload to LEO and price.** No primary SpaceX figure was seen. Starcloud assumes 100 t and Suncatcher assumes 200 t ("Starship 4"). There is no commercial price list.
10. **Live SpaceX rideshare price.** The spacex.com/rideshare page did not render. 2026 pricing comes from a secondary source.
11. **Independent industry-average WUE.** 0.84 L/kWh is Amazon's claim. The LBNL 2024 report has a "Direct Water Consumption" section, but no number was extracted.
12. **Amazon server useful life.** Sources conflict.
13. **All-in AI data center $/MW incl. compute.** Only spoken CEO and analyst estimates ($35–60B/GW) are available, with no audited source.
14. **Suncatcher values left out on purpose.** The HBM "silent data corruption" rate ("one per 107 rad") and the "1 failure per 10 million inferences" figure look like extraction or exponent errors. Verify them against the paper PDF before use.
15. **Projections that need a sensitivity range in the model:**
    - Launch at $3,600 → $1,000 → $300 → $200 → $60 → $30/kg.
    - Ground electricity at $0.04–0.25/kWh.
    - PUE at 1.09–1.54.
