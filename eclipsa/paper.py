"""Numbers and figures for the arXiv preprint:  python -m eclipsa.paper

Writes paper/numbers.tex (LaTeX macros, so no number in the paper is typed by hand) and
paper/fig_*.png (the results/ charts with light background for print).
Run after eclipsa.report, eclipsa.real_sats, eclipsa.sensitivity and eclipsa.starship.
"""
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from eclipsa.model import CASES, case_values, load_inputs, run
from eclipsa.orbits import beta_eclipse_minutes, simulate_sso_year
from eclipsa.sensitivity import monte_carlo, win_probability

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
OUT = ROOT / "paper"

FIGURES = ["eclipse_season", "real_shadow", "mass_breakdown", "sobol_indices", "starship_mass", "starship_budget"]

# Best sourced (published-hardware) values together, used for the mass-gap check in Section 4.
BEST_SOURCED = {"array_specific_power_w_kg": 200, "structure_fraction": 0.10,
                "radiator_kg_per_m2_side": 3.5, "battery_specific_energy_wh_kg": 250}

# Cooper & Nikas, arXiv:2611.19726, Table 2, 550 km dawn-dusk (same values as tests/test_orbits.py)
COOPER_550 = {"max_min": 21.7, "days": 97, "hours": 424}


def tex_num(x, nd=0):
    """1234.5 -> 1{,}235 (thin-space thousands for LaTeX)."""
    s = f"{x:,.{nd}f}".replace(",", "\\,")
    return "$-$" + s[1:] if s.startswith("-") else s


def real_sat_rows():
    rows = {}
    for line in (RES / "real_satellites.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (.+?) \| (.+?) \| ([\d.]+) % \| (.+?) \|$", line)
        if m:
            rows[m.group(1)] = (m.group(2), float(m.group(3)), m.group(4))
    return rows


def numbers():
    raw = load_inputs()
    res = {c: run(case_values(raw, c)) for c in CASES}
    pause = run(case_values(raw, "base"), "pause")
    b = res["base"]
    m = {}

    def put(name, value):
        m[name] = value

    bv = lambda k: raw[k]["base"]  # noqa: E731
    put("inPmadEff", tex_num(100 * bv("pmad_efficiency"), 1))
    put("inBusOver", tex_num(100 * bv("bus_overhead_fraction")))
    put("inEol", tex_num(100 * bv("array_eol_retention")))
    put("inArrayWkg", tex_num(bv("array_specific_power_w_kg")))
    put("inArrayWkgLo", tex_num(raw["array_specific_power_w_kg"]["low"]))
    put("inArrayWkgHi", tex_num(raw["array_specific_power_w_kg"]["high"]))
    put("inChipC", tex_num(bv("chip_max_temp_c")))
    put("inDeltaT", tex_num(bv("chip_to_radiator_dt_k")))
    put("inStruct", tex_num(100 * bv("structure_fraction")))
    put("inBuildMUSDperMW", tex_num(bv("ground_build_usd_per_kw") / 1000, 1))
    put("inBldgLife", tex_num(bv("ground_facility_life_years")))
    put("inPue", tex_num(bv("ground_pue"), 2))
    put("inElecCents", tex_num(100 * bv("ground_electricity_usd_kwh"), 2))
    put("inLife", tex_num(bv("lifetime_years")))
    put("nInputs", len(raw))
    put("nAssumptions", sum(1 for s in raw.values() if s["kind"] == "assumption"))
    put("itKw", tex_num(raw["it_power_kw"]["base"]))
    for c, tag in zip(CASES, ("Lo", "Base", "Hi")):
        r = res[c]
        put(f"arrayArea{tag}", tex_num(r.array_area_m2))
        put(f"battery{tag}", tex_num(r.battery_kwh))
        put(f"radArea{tag}", tex_num(r.radiator_area_m2))
        put(f"massT{tag}", tex_num(r.mass_total_kg / 1000, 1))
        put(f"kgkw{tag}", tex_num(r.kg_per_kw))
        put(f"be{tag}", tex_num(r.breakeven_launch_usd_kg))
    put("radFlux", tex_num(b.radiator_flux_w_m2))
    put("radTempK", tex_num(b.radiator_temp_k))
    put("groundKwYr", tex_num(b.ground_usd_kw_yr))
    put("launchRatioToday", tex_num(b.launch_to_ground_ratio, 0))
    put("launchToday", tex_num(raw["launch_price_usd_kg"]["base"]))
    put("pauseBe", tex_num(pause.breakeven_launch_usd_kg))
    put("pauseAvail", tex_num(100 * pause.availability, 1))
    for key, tag in (("mass_array_kg", "Array"), ("mass_radiator_kg", "Rad"), ("mass_compute_kg", "Compute"),
                     ("mass_structure_kg", "Struct"), ("mass_battery_kg", "Bat"), ("mass_pmad_kg", "Pmad")):
        put(f"share{tag}", tex_num(100 * getattr(b, key) / b.mass_total_kg))
    put("kgkwBestSourced", tex_num(run(case_values(raw, "base", BEST_SOURCED)).kg_per_kw))

    # orbits
    s650, s550 = simulate_sso_year(650), simulate_sso_year(550)
    put("eclMaxSixFifty", tex_num(s650["max_eclipse_min"], 1))
    put("eclDaysSixFifty", s650["eclipse_days"])
    put("eclHoursSixFifty", tex_num(s650["eclipse_hours_per_year"]))
    put("eclPctSixFifty", tex_num(100 * s650["eclipse_hours_per_year"] / 8760, 2))
    put("eclMaxFiveFifty", tex_num(s550["max_eclipse_min"], 1))
    put("eclDaysFiveFifty", s550["eclipse_days"])
    put("eclHoursFiveFifty", tex_num(s550["eclipse_hours_per_year"]))
    put("cooperMax", COOPER_550["max_min"])
    put("cooperDays", COOPER_550["days"])
    put("cooperHours", COOPER_550["hours"])
    leo = beta_eclipse_minutes(550, 0.0)
    o_leo = run(case_values(raw, "base", {"altitude_km": 550, "eclipse_max_min": leo}))
    put("leoEclMin", tex_num(leo, 1))
    put("leoBattery", tex_num(o_leo.battery_kwh))
    put("orbitGainPct", tex_num(100 * (b.breakeven_launch_usd_kg / o_leo.breakeven_launch_usd_kg - 1)))

    rs = real_sat_rows()
    sl = rs["Starlink above 400 km"]
    put("nStarlink", tex_num(int(sl[0])))
    put("starlinkShadow", tex_num(sl[1], 0))
    dd = next(v for k, v in rs.items() if k.startswith("Dawn-dusk, node near 06:00, 620"))
    put("nDawnDusk", dd[0])
    lo, hi = re.findall(r"([\d.]+) %", dd[2])
    put("ddShadowLo", lo)
    put("ddShadowHi", hi)
    put("modelShadow", tex_num(rs["Eclipsa model: 650 km, 06:00 node, same day"][1], 1))

    # sensitivity
    sj = json.loads((RES / "sensitivity.json").read_text())
    put("nMc", tex_num(sj["mc_cases"]))
    put("nMcFail", sj["mc_infeasible"])
    for tag, (p10, p50, p90) in (("Ind", sj["breakeven_p10_p50_p90"]),
                                 ("Co", sj["breakeven_comonotone_p10_p50_p90"])):
        put(f"be{tag}Ten", tex_num(p10)); put(f"be{tag}Med", tex_num(p50)); put(f"be{tag}Ninety", tex_num(p90))
    for label, tag in (("cheap", "Cheap"), ("expensive", "Dear")):
        v = next(val for k, val in sj["electricity_scenarios"].items() if k.startswith(label))
        put(f"be{tag}Ten", tex_num(v[0])); put(f"be{tag}Med", tex_num(v[1])); put(f"be{tag}Ninety", tex_num(v[2]))
    sob = {s["name"]: s for s in sj["sobol"]}
    put("nUncertain", len(sj["sobol"]))
    for name, tag in (("array_specific_power_w_kg", "Array"), ("ground_build_usd_per_kw", "GroundBuild"),
                      ("ground_facility_life_years", "GroundLife"), ("lifetime_years", "Life"),
                      ("radiator_kg_per_m2_side", "RadMass")):
        put(f"st{tag}", f"{sob[name]['ST']:.2f}")
    top = {"array_specific_power_w_kg", "ground_build_usd_per_kw", "ground_facility_life_years",
           "lifetime_years", "radiator_kg_per_m2_side"}
    put("stRest", f"{sum(s['ST'] for n, s in sob.items() if n not in top):.2f}")
    put("nRest", len(sob) - len(top))
    rad_names = [n for n in sob if n.startswith("radiator") or n in ("chip_to_radiator_dt_k", "earth_view_factor",
                                                                    "earth_olr_w_m2", "earth_albedo")]
    put("nRadInputs", len(rad_names))
    put("stRadGroup", tex_num(100 * sum(sob[n]["ST"] for n in rad_names)))

    # SpaceX targets
    st = json.loads((RES / "starship.json").read_text())
    d = {x["design"].split(" (")[0]: x for x in st["designs"]}
    tgt, v2 = d["SpaceX target"], d["Starlink V2 mini mass per kW"]
    opt, base = d["All inputs optimistic, no eclipse"], d["Our base case"]
    put("spacexKgKw", tex_num(st["spacex_kg_per_kw"]))
    put("starshipGoal", tex_num(st["starship_cost_goal_usd_kg"]))
    put("groundLife", tex_num(st["ground_usd_per_kw_over_life_median"]))
    put("rackLo", st["server_kg_per_kw_range"][0]); put("rackHi", st["server_kg_per_kw_range"][1])
    put("vTwoKgKw", tex_num(v2["kg_per_kw"], 1))
    put("vTwoArrayKgKw", tex_num(st["starlink_v2mini_kg_per_kw_array"], 1))
    put("optKgKw", tex_num(opt["kg_per_kw"], 1))
    for x, tag in ((tgt, "Tgt"), (v2, "VTwo"), (opt, "Opt"), (base, "Base")):
        put(f"launchKw{tag}", tex_num(x["launch_usd_per_kw"]))
        put(f"share{tag}Budget", tex_num(100 * x["launch_share_of_budget_median"]))
        p10, p50, p90 = x["left_usd_per_kw_p10_p50_p90"]
        put(f"left{tag}Ten", tex_num(p10)); put(f"left{tag}Med", tex_num(p50)); put(f"left{tag}Ninety", tex_num(p90))
        put(f"fits{tag}", tex_num(100 * x["share_cases_launch_fits"]))
    put("targetVsVTwo", tex_num(v2["kg_per_kw"] / st["spacex_kg_per_kw"], 1))

    # one launch price for "how often does orbit win": the Starship goal, with mass uncertain too
    be = monte_carlo(raw)["breakeven"]
    put("winAtGoal", tex_num(100 * float(win_probability(be, [st["starship_cost_goal_usd_kg"]])[0])))
    return m


def write_numbers(m):
    lines = ["% Generated by python -m eclipsa.paper. Do not edit by hand."]
    for k, v in m.items():
        assert re.fullmatch(r"[A-Za-z]+", k), k
        lines.append(f"\\newcommand{{\\{k}}}{{{v}}}")
    (OUT / "numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def light_figures():
    """The site charts are grey on black; inverting gives clean black-on-white print versions."""
    for name in FIGURES:
        im = Image.open(RES / f"{name}.png").convert("RGB")
        ImageOps.invert(im).save(OUT / f"fig_{name}.png", optimize=True)


def main():
    OUT.mkdir(exist_ok=True)
    m = numbers()
    write_numbers(m)
    light_figures()
    print(len(m), "macros;", len(FIGURES), "figures ->", OUT)


if __name__ == "__main__":
    main()
