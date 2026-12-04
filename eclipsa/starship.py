"""What has to be true for SpaceX's orbital compute plan?

python -m eclipsa.starship
Writes results/starship.md, results/starship.json, results/starship_mass.png and results/starship_budget.png.

SpaceX's public numbers (sources in docs/starship.md):
- "100kW of compute power per tonne" of satellite  →  10 kg per kW of compute
  (SpaceX statement on the xAI merger, Feb 2026, as quoted by DCD and Via Satellite).
- Starship aims to "reduce the cost to reach orbit by 99% or more relative to the historical average
  launch cost" of $18,500/kg  →  $185/kg (SpaceX EU prospectus, 5 June 2026, PDF p. 71).

We ask two questions with our open model:
1. Mass: how far is 10 kg/kW from what published hardware allows today?
2. Money: if a satellite reaches a given kg/kW, how much is left to build it after a $185/kg launch?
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
PARTS = [("Compute (servers)", "mass_compute_kg"), ("Solar array", "mass_array_kg"),
         ("Batteries", "mass_battery_kg"), ("Radiators", "mass_radiator_kg"),
         ("Power electronics", "mass_pmad_kg"), ("Structure", "mass_structure_kg")]


def designs(raw):
    """Three designs: our base case, the best published hardware with no eclipse, SpaceX's target."""
    base = run(case_values(raw, "base"))
    best_v = {**case_values(raw, "high"), "altitude_km": 1400, "eclipse_max_min": 0.0}
    best = run(best_v)
    return base, best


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


def fig_mass(base, best):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    shades = ["#F2F2F2", "#C8C8C8", "#9E9E9E", "#747474", "#4F4F4F", "#2E2E2E"]
    rows = [("Our base case", base), ("Best published hardware,\nno eclipse", best)]
    for i, (_, r) in enumerate(rows):
        left = 0.0
        for (lab, key), col in zip(PARTS, shades):
            w = getattr(r, key) / r.mass_total_kg * r.kg_per_kw
            ax.barh(i, w, left=left, color=col, edgecolor=BG, label=lab if i == 0 else None)
            left += w
        ax.text(left + 1, i, f"{r.kg_per_kw:.0f} kg/kW", va="center", color=FG)
    ax.barh(2, SPACEX_KG_PER_KW, color="#F2F2F2", hatch="///", edgecolor=BG)
    ax.text(SPACEX_KG_PER_KW + 1, 2, "10 kg/kW", va="center", color=FG)
    ax.set_yticks(range(3))
    ax.set_yticklabels([r[0] for r in rows] + ["SpaceX target\n(100 kW per tonne)"], fontsize=9)
    ax.axvline(base.mass_compute_kg / 100, color=MUTED, lw=0.8, ls=":")
    ax.invert_yaxis()
    ax.set_xlabel("Satellite mass per kW of compute (kg/kW)")
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="lower right")
    ax.set_title("100 kW per tonne: today's servers alone use the whole budget", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "starship_mass.png", dpi=180)
    plt.close(fig)


def fig_budget(g, life, base, best):
    m = np.logspace(np.log10(5), np.log10(120), 200)
    q = np.array([np.percentile(budget(g, life, x), [10, 50, 90]) for x in m])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.fill_between(m, q[:, 0], q[:, 2], color="#2A2A2A", lw=0, label="Break-even, P10–P90")
    ax.plot(m, q[:, 1], color=FG, lw=2, label="Break-even, median (launch + build may cost this)")
    ax.axhline(STARSHIP_TARGET_USD_KG, color=MUTED, lw=1)
    ax.text(5.3, STARSHIP_TARGET_USD_KG * 1.08, "Starship goal: −99 % → $185/kg (launch alone)", color=MUTED, fontsize=9)
    ax.axhline(FALCON9_USD_KG, color=MUTED, lw=0.6, ls=":")
    ax.text(5.3, FALCON9_USD_KG * 1.08, "Falcon 9 today ~$3 600/kg", color=MUTED, fontsize=9)
    for x, lab in [(SPACEX_KG_PER_KW, "SpaceX\n10"), (best.kg_per_kw, f"best\npublished\n{best.kg_per_kw:.0f}"),
                   (base.kg_per_kw, f"our base\n{base.kg_per_kw:.0f}")]:
        ax.axvline(x, color=MUTED, lw=0.6)
        ax.text(x * 1.03, 32, lab, color=FG, fontsize=8, va="bottom")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_ylim(30, 6000)
    ax.set_xlabel("Satellite mass per kW of compute (kg/kW)")
    ax.set_ylabel("$ per kg for launch + build")
    ax.set_title("The whole bet is mass per kW", loc="left")
    ax.legend(frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(0.0, 0.12))
    from matplotlib.ticker import FixedLocator, FuncFormatter
    ax.xaxis.set_major_locator(FixedLocator([5, 10, 20, 50, 100]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}".replace(",", " ")))
    fig.tight_layout()
    fig.savefig(OUT / "starship_budget.png", dpi=180)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    raw = load_inputs()
    base, best = designs(raw)
    k = scale_needed(best)
    g, life = ground_cost_samples(raw)

    rows = []
    for label, kgkw, avail in [("SpaceX target", SPACEX_KG_PER_KW, 1.0),
                               ("Best published hardware, no eclipse", best.kg_per_kw, 1.0),
                               ("Our base case (650 km, batteries)", base.kg_per_kw, 1.0)]:
        b = budget(g, life, kgkw, avail)
        p10, p50, p90 = np.percentile(b, [10, 50, 90])
        left = np.percentile(b - STARSHIP_TARGET_USD_KG, [10, 50, 90])
        win = float((b > STARSHIP_TARGET_USD_KG).mean())
        rows.append({"design": label, "kg_per_kw": kgkw, "breakeven_p10_p50_p90": [p10, p50, p90],
                     "left_for_build_p10_p50_p90": list(left), "share_launch_fits": win})

    server = raw["server_kg_per_kw"]
    summary = {
        "spacex_kg_per_kw": SPACEX_KG_PER_KW, "starship_target_usd_kg": STARSHIP_TARGET_USD_KG,
        "base_kg_per_kw": base.kg_per_kw, "best_kg_per_kw": best.kg_per_kw,
        "lighter_factor_needed_from_best": k, "lighter_factor_needed_from_base": base.kg_per_kw / SPACEX_KG_PER_KW,
        "server_kg_per_kw_range": [server["high"], server["low"]],
        "designs": rows,
    }
    (OUT / "starship.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    fig_mass(base, best)
    fig_budget(g, life, base, best)

    fmt = lambda x: f"{x:,.0f}".replace(",", " ")  # noqa: E731
    parts = lambda r: " · ".join(f"{lab.split(' (')[0].lower()} {getattr(r, key) / 100:.1f}" for lab, key in PARTS)  # noqa: E731
    md = [
        "# What has to be true for 100 kW per tonne?",
        "",
        "Generated by `python -m eclipsa.starship`. Method and sources: [docs/starship.md](../docs/starship.md).",
        "",
        "SpaceX's public plan rests on two numbers: satellites with **100 kW of compute per tonne** (10 kg/kW) and a",
        f"Starship launch cost **99 % below** the historical $18 500/kg, i.e. **${STARSHIP_TARGET_USD_KG:.0f}/kg** or less.",
        "We put both into our open model.",
        "",
        "## 1. Mass",
        "",
        "| Design | kg per kW of compute | Where the mass goes (kg/kW) |",
        "|---|---|---|",
        f"| Our base case (650 km dawn-dusk, batteries) | {base.kg_per_kw:.1f} | {parts(base)} |",
        f"| Best published hardware, no eclipse (every input at its optimistic value, 1 400 km) | {best.kg_per_kw:.1f} | {parts(best)} |",
        f"| SpaceX target | {SPACEX_KG_PER_KW:.0f} | – |",
        "",
        f"- Today's AI server racks weigh **{server['high']}–{server['low']} kg per kW** on the ground (DGX H100/B200, GB200 NVL72).",
        "  That alone is the whole 10 kg/kW budget, before any solar array, radiator or structure.",
        f"- Even with every input at its best published value and no eclipse, the module weighs {best.kg_per_kw:.1f} kg/kW.",
        f"  Reaching 10 kg/kW needs **every subsystem about {k:.1f}× lighter** than that "
        f"({base.kg_per_kw / SPACEX_KG_PER_KW:.1f}× lighter than our base case).",
        "- So 100 kW per tonne means space-native compute (bare boards, no ground chassis), solar arrays well beyond",
        "  200 W/kg and much lighter radiators – all at once.",
        "",
        "![Mass](starship_mass.png)",
        "",
        f"## 2. Money, at a ${STARSHIP_TARGET_USD_KG:.0f}/kg launch",
        "",
        "Break-even = what launch **plus** satellite build may cost per kg so that one kW of orbital compute costs the same",
        "per year as a ground data center (chips excluded on both sides, US average power price, 20 000 draws).",
        "",
        "| Design | kg/kW | Break-even $/kg (P10 / median / P90) | Left to build the satellite after launch, $/kg (median) | Cases where launch alone fits |",
        "|---|---|---|---|---|",
    ] + [f"| {r['design']} | {r['kg_per_kw']:.1f} | {fmt(r['breakeven_p10_p50_p90'][0])} / {fmt(r['breakeven_p10_p50_p90'][1])} / {fmt(r['breakeven_p10_p50_p90'][2])} | {fmt(r['left_for_build_p10_p50_p90'][1])} | {100 * r['share_launch_fits']:.0f} % |" for r in rows] + [
        "",
        "If SpaceX reaches 100 kW per tonne, the economics close with room to spare: after a $185/kg launch, about",
        f"${fmt(rows[0]['left_for_build_p10_p50_p90'][1])} per kg is left to build the satellite. At our base mass, nothing is left.",
        "**The whole bet is mass per kW, not launch price alone.**",
        "",
        "![Budget](starship_budget.png)",
        "",
        "## Not included",
        "",
        "Satellite build cost per kg is not known publicly, so we report the budget left for it instead of a verdict.",
        "Chips, data links, radiation and replacement of failed hardware are outside this comparison (see docs/study.md).",
        "",
    ]
    (OUT / "starship.md").write_text("\n".join(md), encoding="utf-8")
    print(f"base {base.kg_per_kw:.1f} | best {best.kg_per_kw:.1f} | factor {k:.2f} |",
          " | ".join(f"{r['design'][:12]}: B50 {r['breakeven_p10_p50_p90'][1]:.0f} left {r['left_for_build_p10_p50_p90'][1]:.0f} fit {r['share_launch_fits']:.2f}" for r in rows))


if __name__ == "__main__":
    main()
