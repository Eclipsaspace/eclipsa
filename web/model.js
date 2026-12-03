// Eclipsa single-module model – a line-by-line port of eclipsa/model.py (run()).
// tests/test_web_model.py checks that both give the same numbers on random inputs.
export const SIGMA = 5.670e-8;
const MU_EARTH = 398600.4418;
const R_EARTH = 6378.137;
const HOURS_PER_YEAR = 8760.0;

export function orbitalPeriodMin(altitudeKm) {
  const a = R_EARTH + altitudeKm;
  return (2 * Math.PI * Math.sqrt(a ** 3 / MU_EARTH)) / 60.0;
}

function radiatorNetFlux(tK, eps, alpha, sides, solar, sunFrac, F, olr, albedo) {
  const emitted = sides * eps * SIGMA * tK ** 4;
  const sunlight = alpha * solar * sunFrac;
  const earth = F * (eps * olr + alpha * albedo * solar);
  return emitted - sunlight - earth;
}

export function run(v, mode = "battery") {
  const pIt = v.it_power_kw;
  const period = orbitalPeriodMin(v.altitude_km);
  const pLoads = pIt * (1 + v.bus_overhead_fraction);
  const pBus = pLoads / v.pmad_efficiency;

  let batteryKwh = 0, pCharge = 0, availability = 1.0;
  if (mode === "battery") {
    const tEcl = v.eclipse_max_min / 60.0;
    const tSun = (period - v.eclipse_max_min) / 60.0;
    const eNeeded = pBus * tEcl;
    batteryKwh = eNeeded > 0 ? eNeeded / v.battery_dod : 0;
    pCharge = eNeeded > 0 ? eNeeded / v.battery_roundtrip_efficiency / tSun : 0;
  } else {
    availability = 1.0 - v.eclipse_annual_fraction;
  }

  const pArrayEol = pBus + pCharge;
  const pArrayBol = pArrayEol / v.array_eol_retention;
  const arrayArea = (pArrayBol * 1000) / (v.solar_constant_w_m2 * v.cell_efficiency * v.packing_factor);

  const heatKw = pBus + pCharge * (1 - v.battery_roundtrip_efficiency);
  const tRad = v.chip_max_temp_c + 273.15 - v.chip_to_radiator_dt_k;
  let flux = radiatorNetFlux(tRad, v.radiator_emissivity, v.radiator_absorptivity, v.radiator_sides,
    v.solar_constant_w_m2, v.radiator_sun_fraction, v.earth_view_factor, v.earth_olr_w_m2, v.earth_albedo);
  const emitted = v.radiator_sides * v.radiator_emissivity * SIGMA * tRad ** 4;
  flux -= (1 - v.radiator_fin_efficiency) * emitted;
  if (flux <= 0) return { error: `The radiator cannot reject heat at ${tRad.toFixed(0)} K.` };
  const radArea = (heatKw * 1000) / flux;

  const mCompute = pIt * v.server_kg_per_kw;
  const mArray = (pArrayBol * 1000) / v.array_specific_power_w_kg;
  const mBattery = (batteryKwh * 1000) / v.battery_specific_energy_wh_kg;
  const mRadiator = radArea * v.radiator_sides * v.radiator_kg_per_m2_side;
  const mPmad = (pArrayBol * 1000) / v.pmad_specific_power_w_kg;
  const subtotal = mCompute + mArray + mBattery + mRadiator + mPmad;
  const mStructure = subtotal * v.structure_fraction;
  const mTotal = subtotal + mStructure;
  const kgPerKw = mTotal / pIt;

  const orbit = (kgPerKw * v.launch_price_usd_kg) / v.lifetime_years / availability;
  const ground = v.ground_build_usd_per_kw / v.ground_facility_life_years
    + v.ground_pue * HOURS_PER_YEAR * v.ground_electricity_usd_kwh;
  const breakeven = (ground * v.lifetime_years * availability) / kgPerKw;

  return {
    mode, period_min: period, availability, bus_power_kw: pBus, array_power_eol_kw: pArrayEol,
    array_power_bol_kw: pArrayBol, array_area_m2: arrayArea, battery_kwh: batteryKwh, heat_kw: heatKw,
    radiator_temp_k: tRad, radiator_flux_w_m2: flux, radiator_area_m2: radArea,
    mass_compute_kg: mCompute, mass_array_kg: mArray, mass_battery_kg: mBattery,
    mass_radiator_kg: mRadiator, mass_pmad_kg: mPmad, mass_structure_kg: mStructure,
    mass_total_kg: mTotal, kg_per_kw: kgPerKw, orbit_launch_usd_kw_yr: orbit, ground_usd_kw_yr: ground,
    launch_to_ground_ratio: orbit / ground, breakeven_launch_usd_kg: breakeven,
  };
}
