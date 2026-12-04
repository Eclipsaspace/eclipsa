"""What has to be true for SpaceX's orbital compute plan?

python -m eclipsa.starship
Writes results/starship.md, results/starship.json, results/starship_mass.png and results/starship_budget.png.

SpaceX's public numbers (sources in docs/starship.md):
- "100 kW of compute power per tonne" of satellite  →  10 kg per kW of compute
  (SpaceX FCC filing SAT-LOA-20260108-00016, as reported by Via Satellite, 2 Feb 2026).
- Starship cost goal: "reduce the cost to reach orbit by 99% or more relative to the historical average
  launch cost" of $18,500/kg  →  $185/kg (SpaceX EU prospectus, 5 June 2026, PDF p. 71).

We ask two questions with our open model:
1. Mass: how far is 10 kg/kW from what published hardware allows today?
2. Money: per kW of compute, how much is left to build the satellite after a $185/kg launch?
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from eclipsa.model import case_values, ground_cost_per_kw_year, load_inputs, run  # noqa: E402
from eclipsa.sensitivity import SEED, tri_ppf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
FG, MUTED, BG = "#F2F2F2", "#8A8A8A", "#000000"
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": FG, "axes.labelcolor": FG, "axes.edgecolor": MUTED,
    "xtick.color": FG, "ytick.color": FG, "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
})

SPACEX_KG_PER_KW = 10.0                    # 100 kW per tonne
HISTORICAL_USD_KG = 18500.0                # SpaceX prospectus, citing NASA
STARSHIP_TARGET_USD_KG = HISTORICAL_USD_KG * (1 - 0.99)   # "99% or more" → $185/kg at most
FALCON9_USD_KG = 3600.0                    # research/chips-launch-ground.md
# Starlink V2 mini: 575 kg, ~28 kW of solar array (Google's estimate, Suncatcher paper arXiv:2511.19468).
V2MINI_KG, V2MINI_ARRAY_KW = 575.0, 28.0
PARTS = [("Compute (servers)", "mass_compute_kg"), ("Solar array", "mass_array_kg"),
         ("Batteries", "mass_battery_kg"), ("Radiators", "mass_radiator_kg"),
         ("Power electronics", "mass_pmad_kg"), ("Structure", "mass_structure_kg")]


def designs(raw):
    """Our base case, and the lightest design our input ranges allow (every input optimistic, no eclipse)."""
    base = run(case_values(raw, "base"))
    best_v = {**case_values(raw, "high"), "altitude_km": 1400, "eclipse_max_min": 0.0}
    best = run(best_v)
    return base, best


def v2mini_kg_per_kw_load(best, it_power_kw=100.0):
    """Starlink V2 mini in the model's units, kg per kW of load. Its ~28 kW is solar-array power; we convert with
    the array-to-load ratio of the eclipse-free design, so this is a lower bound (a real Starlink also has eclipses)."""
    return V2MINI_KG / V2MINI_ARRAY_KW * best.array_power_bol_kw / it_power_kw


def scale_needed(best):
    """Uniform factor by which every subsystem of the best design must get lighter to reach 10 kg/kW."""
    return best.kg_per_kw / SPACEX_KG_PER_KW


def ground_cost_samples(raw, n=20000, seed=SEED):
    """Ground cost per kW-year (no chips), drawn like Phase 4 (triangular), US average power price."""
    rng = np.random.default_rng(seed)

    def draw(name):
        s = raw[name]
        lo, hi = sorted((s["low"], s["high"]))
        return tri_ppf(rng.random(n), lo, s["base"], hi)
    g = ground_cost_per_kw_year(draw("ground_build_usd_per_kw"), draw("ground_facility_life_years"),
                                draw("ground_pue"), raw["ground_electricity_usd_kwh"]["base"])
    life = draw("lifetime_years")
    return g, life


def budget(g, life, kg_per_kw, availability=1.0):
    """Break-even launch + build budget ($/kg) for a module with this mass per kW."""
    return g * life * availability / kg_per_kw


BEST_LABEL = "All inputs optimistic,\nno eclipse"


def fig_mass(base, best, v2):
    fig, ax = plt.subplots(figsize=(8, 3.9))
    shades = ["#F2F2F2", "#C8C8C8", "#9E9E9E", "#747474", "#4F4F4F", "#2E2E2E"]
    rows = [("Our base case", base), (BEST_LABEL, best)]
    for i, (_, r) in enumerate(rows):
        left = 0.0
        for (lab, key), col in zip(PARTS, shades):
            w = getattr(r, key) / r.mass_total_kg * r.kg_per_kw
            ax.barh(i, w, left=left, color=col, edgecolor=BG, label=lab if i == 0 else None)
            left += w
        ax.text(left + 1, i, f"{r.kg_per_kw:.0f} kg/kW", va="center", color=FG)
    ax.barh(2, v2, color="#5A5A5A", edgecolor=BG)
    ax.text(v2 + 1, 2, f"≥ {v2:.0f} kg/kW", va="center", color=FG)
    ax.barh(3, SPACEX_KG_PER_KW, color="#F2F2F2", hatch="///", edgecolor=BG)
    ax.text(SPACEX_KG_PER_KW + 1, 3, "10 kg/kW", va="center", color=FG)
    ax.set_yticks(range(4))
    ax.set_yticklabels([r[0] for r in rows] + ["Starlink V2 mini\n(whole satellite)", "SpaceX target\n(100 kW per tonne)"], fontsize=9)
    ax.axvline(base.mass_compute_kg / 100, color=MUTED, lw=0.8, ls=":")
    ax.invert_yaxis()
    ax.set_xlabel("Satellite mass per kW of load (kg/kW)")
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="lower right")
    ax.set_title("100 kW per tonne: ground server racks alone use the whole budget", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "starship_mass.png", dpi=180)
    plt.close(fig)


def fig_budget(g, life, base, best, v2):
    from matplotlib.ticker import FixedLocator, FuncFormatter
    m = np.logspace(np.log10(5), np.log10(120), 200)
    q = np.array([np.percentile(budget(g, life, x), [10, 50, 90]) for x in m])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.fill_between(m, q[:, 0], q[:, 2], color="#2A2A2A", lw=0, label="Break-even, P10–P90")
    ax.plot(m, q[:, 1], color=FG, lw=2, label="Break-even, median (launch + build may cost this)")
    ax.axhline(STARSHIP_TARGET_USD_KG, color=MUTED, lw=1)
    ax.text(5.3, STARSHIP_TARGET_USD_KG * 1.08, "Starship cost goal: −99 % → $185/kg (launch alone)", color=MUTED, fontsize=9)
    ax.axhline(FALCON9_USD_KG, color=MUTED, lw=0.6, ls=":")
    ax.text(5.3, FALCON9_USD_KG * 1.08, "Falcon 9 today ~$3 600/kg", color=MUTED, fontsize=9)
    for x, lab in [(SPACEX_KG_PER_KW, "SpaceX\ntarget\n10"), (v2, f"Starlink\nV2 mini\n≥{v2:.0f}"),
                   (base.kg_per_kw, f"our base\n{base.kg_per_kw:.0f}")]:
        ax.axvline(x, color=MUTED, lw=0.6)
        ax.text(x * 1.03, 32, lab, color=FG, fontsize=8, va="bottom")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_ylim(30, 6000)
    ax.xaxis.set_major_locator(FixedLocator([5, 10, 20, 50, 100]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}".replace(",", " ")))
    ax.set_xlabel("Satellite mass per kW of compute (kg/kW)")
    ax.set_ylabel("$ per kg for launch + build")
    ax.set_title("The whole bet is mass per kW", loc="left")
    ax.legend(frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(0.0, 0.12))
    fig.tight_layout()
    fig.savefig(OUT / "starship_budget.png", dpi=180)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    raw = load_inputs()
    base, best = designs(raw)
    v2 = v2mini_kg_per_kw_load(best, raw["it_power_kw"]["base"])
    g, life = ground_cost_samples(raw)
    per_kw = g * life                                  # what one kW of ground compute costs over the module's life

    rows = []
    for label, kgkw in [("SpaceX target (100 kW per tonne)", SPACEX_KG_PER_KW),
                        ("Starlink V2 mini mass per kW (lower bound)", v2),
                        ("All inputs optimistic, no eclipse", best.kg_per_kw),
                        ("Our base case (650 km, batteries)", base.kg_per_kw)]:
        launch = STARSHIP_TARGET_USD_KG * kgkw         # $ per kW of compute
        left = per_kw - launch
        rows.append({"design": label, "kg_per_kw": kgkw, "launch_usd_per_kw": launch,
                     "left_usd_per_kw_p10_p50_p90": [float(x) for x in np.percentile(left, [10, 50, 90])],
                     "launch_share_of_budget_median": float(np.median(launch / per_kw)),
                     "share_cases_launch_fits": float((left > 0).mean())})

    server = raw["server_kg_per_kw"]
    n_assume_opt = sum(1 for s_ in raw.values() if s_["kind"] == "assumption" and s_["low"] != s_["high"])
    summary = {
        "spacex_kg_per_kw": SPACEX_KG_PER_KW, "starship_cost_goal_usd_kg": STARSHIP_TARGET_USD_KG,
        "base_kg_per_kw": base.kg_per_kw, "optimistic_no_eclipse_kg_per_kw": best.kg_per_kw,
        "starlink_v2mini_kg_per_kw_load_lower_bound": v2, "starlink_v2mini_kg_per_kw_array": V2MINI_KG / V2MINI_ARRAY_KW,
        "ground_usd_per_kw_over_life_median": float(np.median(per_kw)),
        "server_kg_per_kw_range": [server["high"], server["low"]], "designs": rows,
    }
    (OUT / "starship.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    fig_mass(base, best, v2)
    fig_budget(g, life, base, best, v2)

    fmt = lambda x: f"{x:,.0f}".replace(",", " ")  # noqa: E731
    parts = lambda r: " · ".join(f"{lab.split(' (')[0].lower()} {getattr(r, key) / 100:.1f}" for lab, key in PARTS)  # noqa: E731
    md = [
        "# What has to be true for 100 kW per tonne?",
        "",
        "Generated by `python -m eclipsa.starship`. Method and sources: [docs/starship.md](../docs/starship.md).",
        "",
        "SpaceX's plan rests on two public numbers: satellites with **100 kW of compute per tonne** (10 kg/kW; FCC filing,",
        f"as reported) and a Starship cost goal **99 % below** the historical $18 500/kg, i.e. **${STARSHIP_TARGET_USD_KG:.0f}/kg** or less",
        "(SpaceX prospectus). We put both into our open model.",
        "",
        "## 1. Mass",
        "",
        "| Design | kg per kW | Where the mass goes (kg/kW) |",
        "|---|---|---|",
        f"| Our base case (650 km dawn-dusk, batteries) | {base.kg_per_kw:.1f} | {parts(base)} |",
        f"| All inputs at their optimistic value, 1 400 km dawn-dusk (no eclipse, no battery) | {best.kg_per_kw:.1f} | {parts(best)} |",
        f"| Starlink V2 mini, whole satellite: 575 kg for ~28 kW of solar array (Google's estimate) | ≥ {v2:.1f} per kW of load ({V2MINI_KG / V2MINI_ARRAY_KW:.1f} per kW of array) | – |",
        f"| SpaceX target | {SPACEX_KG_PER_KW:.0f} | – |",
        "",
        f"- AI server racks on the ground weigh **{server['high']}–{server['low']} kg per kW** (DGX H100/B200, GB200 NVL72). That alone fills",
        "  the 10 kg/kW budget. It is also the least space-specific number in our model: nobody would fly a ground chassis.",
        f"- SpaceX already flies about {V2MINI_KG / V2MINI_ARRAY_KW:.0f} kg per kW of solar power (Starlink V2 mini). The target is about",
        f"  **{v2 / SPACEX_KG_PER_KW:.1f}× lighter per kW** than that, while also carrying the compute and rejecting all of its heat.",
        f"- With every input at its optimistic end and no eclipse, our model gives {best.kg_per_kw:.1f} kg/kW. {n_assume_opt} of those",
        "  optimistic values are our own assumptions, not published hardware.",
        "- So 100 kW per tonne needs space-native compute (bare boards, no ground chassis), solar arrays and radiators",
        "  lighter than anything in our sources, all at once.",
        "",
        "![Mass](starship_mass.png)",
        "",
        f"## 2. Money, per kW of compute, at a ${STARSHIP_TARGET_USD_KG:.0f}/kg launch",
        "",
        f"Over a {raw['lifetime_years']['base']}-year module life, one kW of ground compute costs about **${fmt(np.median(per_kw))}** without chips",
        "(build cost share + power; US average power price; 20 000 draws). That budget does not depend on satellite mass.",
        "What mass changes is how much of it launch eats.",
        "",
        "| Design | kg/kW | Launch per kW | Launch share of the budget | Left to build the satellite, per kW (P10 / median / P90) |",
        "|---|---|---|---|---|",
    ] + [f"| {r['design']} | {r['kg_per_kw']:.1f} | ${fmt(r['launch_usd_per_kw'])} | {100 * r['launch_share_of_budget_median']:.0f} % | ${fmt(r['left_usd_per_kw_p10_p50_p90'][0])} / ${fmt(r['left_usd_per_kw_p10_p50_p90'][1])} / ${fmt(r['left_usd_per_kw_p10_p50_p90'][2])} |" for r in rows] + [
        "",
        f"At 100 kW per tonne, launch at $185/kg takes about {100 * rows[0]['launch_share_of_budget_median']:.0f} % of the budget and about",
        f"${fmt(rows[0]['left_usd_per_kw_p10_p50_p90'][1])} per kW is left to build and operate the satellite. At our base mass, launch alone",
        "uses more than the whole budget. **The plan works only if both numbers are hit: the cost goal and the mass target.**",
        "",
        "![Budget](starship_budget.png)",
        "",
        "## Not included",
        "",
        "Satellite build cost is not public, so we report what is left for it instead of a verdict. Chips, data links,",
        "radiation and replacement of failed hardware are outside this comparison (see docs/study.md).",
        "",
    ]
    (OUT / "starship.md").write_text("\n".join(md), encoding="utf-8")
    print(f"base {base.kg_per_kw:.1f} | opt {best.kg_per_kw:.1f} | v2 {v2:.1f} | per kW {np.median(per_kw):.0f} |",
          " | ".join(f"{r['design'][:10]}: launch {r['launch_usd_per_kw']:.0f} share {r['launch_share_of_budget_median']:.2f} left {r['left_usd_per_kw_p10_p50_p90'][1]:.0f}" for r in rows))


if __name__ == "__main__":
    main()
