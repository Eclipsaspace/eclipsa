"""Eclipsa single-module model (Phase 2).

One orbital compute module with a given IT power. The model sizes the solar array, batteries,
radiators and power electronics, adds up the mass and compares the cost per kW of IT power and
year with a data center on the ground. Equations are written out in docs/model.md.

Chips cost the same in orbit and on the ground, so they are left out of both sides.
"""
import math
from dataclasses import dataclass, asdict
from pathlib import Path

import yaml

SIGMA = 5.670e-8          # Stefan–Boltzmann constant, W m^-2 K^-4
MU_EARTH = 398600.4418    # km^3 s^-2
R_EARTH = 6378.137        # km (equatorial)
HOURS_PER_YEAR = 8760.0

INPUTS_FILE = Path(__file__).resolve().parent.parent / "data" / "inputs.yaml"
CASES = ("low", "base", "high")


def load_inputs(path=INPUTS_FILE):
    """Return the raw YAML dict: {name: {low, base, high, unit, kind, ...}}."""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def case_values(raw, case="base", overrides=None):
    """Pick one case (low/base/high) for every parameter, then apply overrides."""
    values = {name: spec[case] for name, spec in raw.items()}
    if overrides:
        values.update(overrides)
    return values


# ---------- building blocks (each one is checked against published numbers in tests/) ----------

def orbital_period_min(altitude_km):
    """Circular orbit period (Kepler's third law)."""
    a = R_EARTH + altitude_km
    return 2 * math.pi * math.sqrt(a ** 3 / MU_EARTH) / 60.0


def radiator_net_flux(t_rad_k, emissivity, absorptivity, sides, solar_w_m2,
                      sun_fraction, earth_view_factor, olr_w_m2, albedo):
    """Net heat rejected per m² of panel (planform).

    emitted  = sides · ε σ T⁴              (deep space sink ≈ 3 K is negligible)
    sunlight = α · S · sun_fraction        (absorbed on the sunlit face)
    earth    = F · (ε · OLR + α · albedo · S)   (Earth infrared + reflected sunlight on one face)
    """
    emitted = sides * emissivity * SIGMA * t_rad_k ** 4
    sunlight = absorptivity * solar_w_m2 * sun_fraction
    earth = earth_view_factor * (emissivity * olr_w_m2 + absorptivity * albedo * solar_w_m2)
    return emitted - sunlight - earth


def launch_cost_per_kw_year(kg_per_kw, launch_usd_kg, lifetime_years):
    """Launch cost spread over the module's life, per kW of IT power."""
    return kg_per_kw * launch_usd_kg / lifetime_years


def ground_cost_per_kw_year(build_usd_per_kw, facility_life_years, pue, electricity_usd_kwh):
    """Ground data center without chips: building amortised over its life + electricity."""
    return build_usd_per_kw / facility_life_years + pue * HOURS_PER_YEAR * electricity_usd_kwh


# ---------- full module ----------

@dataclass
class Result:
    mode: str
    period_min: float
    availability: float          # share of the year the chips compute
    bus_power_kw: float          # power the loads draw from the bus (after PMAD losses)
    array_power_eol_kw: float
    array_power_bol_kw: float
    array_area_m2: float
    battery_kwh: float
    heat_kw: float
    radiator_temp_k: float
    radiator_flux_w_m2: float    # net, per m² of panel
    radiator_area_m2: float
    mass_compute_kg: float
    mass_array_kg: float
    mass_battery_kg: float
    mass_radiator_kg: float
    mass_pmad_kg: float
    mass_structure_kg: float
    mass_total_kg: float
    kg_per_kw: float
    orbit_launch_usd_kw_yr: float
    ground_usd_kw_yr: float
    launch_to_ground_ratio: float
    breakeven_launch_usd_kg: float   # $/kg left for launch AND satellite build at cost parity

    def as_dict(self):
        return asdict(self)


def run(v, mode="battery"):
    """Size one module. v = dict of parameter values (one case). mode: 'battery' or 'pause'."""
    if mode not in ("battery", "pause"):
        raise ValueError("mode must be 'battery' or 'pause'")

    p_it = v["it_power_kw"]
    period = orbital_period_min(v["altitude_km"])

    # Power at the loads and on the bus
    p_loads = p_it * (1 + v["bus_overhead_fraction"])
    p_bus = p_loads / v["pmad_efficiency"]

    # Eclipse handling
    if mode == "battery":
        t_ecl_h = v["eclipse_max_min"] / 60.0
        t_sun_h = (period - v["eclipse_max_min"]) / 60.0
        e_needed_kwh = p_bus * t_ecl_h
        battery_kwh = e_needed_kwh / v["battery_dod"] if e_needed_kwh > 0 else 0.0
        p_charge = e_needed_kwh / v["battery_roundtrip_efficiency"] / t_sun_h if e_needed_kwh > 0 else 0.0
        availability = 1.0
    else:
        battery_kwh = 0.0
        p_charge = 0.0
        availability = 1.0 - v["eclipse_annual_fraction"]

    # Solar array
    p_array_eol = p_bus + p_charge
    p_array_bol = p_array_eol / v["array_eol_retention"]
    array_area = p_array_bol * 1000 / (v["solar_constant_w_m2"] * v["cell_efficiency"] * v["packing_factor"])

    # Heat: everything the loads use, plus PMAD and battery losses, ends on the radiator
    heat_kw = p_bus + p_charge * (1 - v["battery_roundtrip_efficiency"])
    t_rad = v["chip_max_temp_c"] + 273.15 - v["chip_to_radiator_dt_k"]
    flux = radiator_net_flux(
        t_rad, v["radiator_emissivity"], v["radiator_absorptivity"], v["radiator_sides"],
        v["solar_constant_w_m2"], v["radiator_sun_fraction"], v["earth_view_factor"],
        v["earth_olr_w_m2"], v["earth_albedo"])
    # Fin efficiency only scales what the panel emits; absorbed loads stay the same.
    emitted = v["radiator_sides"] * v["radiator_emissivity"] * SIGMA * t_rad ** 4
    flux -= (1 - v["radiator_fin_efficiency"]) * emitted
    if flux <= 0:
        raise ValueError(f"radiator cannot reject heat at {t_rad:.0f} K (net flux {flux:.0f} W/m²)")
    rad_area = heat_kw * 1000 / flux

    # Mass
    m_compute = p_it * v["server_kg_per_kw"]
    m_array = p_array_bol * 1000 / v["array_specific_power_w_kg"]
    m_battery = battery_kwh * 1000 / v["battery_specific_energy_wh_kg"]
    m_radiator = rad_area * v["radiator_sides"] * v["radiator_kg_per_m2_side"]
    m_pmad = p_array_bol * 1000 / v["pmad_specific_power_w_kg"]
    subtotal = m_compute + m_array + m_battery + m_radiator + m_pmad
    m_structure = subtotal * v["structure_fraction"]
    m_total = subtotal + m_structure
    kg_per_kw = m_total / p_it

    # Cost per kW of IT power per year (chips excluded on both sides)
    orbit = launch_cost_per_kw_year(kg_per_kw, v["launch_price_usd_kg"], v["lifetime_years"]) / availability
    ground = ground_cost_per_kw_year(v["ground_build_usd_per_kw"], v["ground_facility_life_years"],
                                     v["ground_pue"], v["ground_electricity_usd_kwh"])
    breakeven = ground * v["lifetime_years"] * availability / kg_per_kw

    return Result(
        mode=mode, period_min=period, availability=availability,
        bus_power_kw=p_bus, array_power_eol_kw=p_array_eol, array_power_bol_kw=p_array_bol,
        array_area_m2=array_area, battery_kwh=battery_kwh, heat_kw=heat_kw,
        radiator_temp_k=t_rad, radiator_flux_w_m2=flux, radiator_area_m2=rad_area,
        mass_compute_kg=m_compute, mass_array_kg=m_array, mass_battery_kg=m_battery,
        mass_radiator_kg=m_radiator, mass_pmad_kg=m_pmad, mass_structure_kg=m_structure,
        mass_total_kg=m_total, kg_per_kw=kg_per_kw,
        orbit_launch_usd_kw_yr=orbit, ground_usd_kw_yr=ground,
        launch_to_ground_ratio=orbit / ground, breakeven_launch_usd_kg=breakeven,
    )


def sensitivity(raw, metric="breakeven_launch_usd_kg", mode="battery"):
    """One-at-a-time: move each parameter to its low and high value, others at base."""
    base = getattr(run(case_values(raw, "base"), mode), metric)
    rows = []
    for name, spec in raw.items():
        if spec["low"] == spec["high"]:
            continue
        lo = getattr(run(case_values(raw, "base", {name: spec["low"]}), mode), metric)
        hi = getattr(run(case_values(raw, "base", {name: spec["high"]}), mode), metric)
        rows.append({"name": name, "low": lo, "high": hi, "swing": abs(hi - lo)})
    rows.sort(key=lambda r: r["swing"], reverse=True)
    return base, rows
