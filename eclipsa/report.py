"""Build results/ from data/inputs.yaml:  python -m eclipsa.report"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from eclipsa.model import CASES, case_values, load_inputs, run, sensitivity  # noqa: E402
from eclipsa.orbits import beta_eclipse_minutes, simulate_sso_year  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
FG, MUTED, BG = "#F2F2F2", "#8A8A8A", "#000000"
LABEL = {"low": "pessimistic", "base": "base", "high": "optimistic"}
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": FG, "axes.labelcolor": FG, "axes.edgecolor": MUTED,
    "xtick.color": FG, "ytick.color": FG, "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
})


def fmt(x, nd=0):
    return f"{x:,.{nd}f}".replace(",", " ")


def inputs_table(raw):
    lines = ["| Parameter | Pessimistic (low) | Base | Optimistic (high) | Unit | Kind | Source / note |",
             "|---|---|---|---|---|---|---|"]
    for name, s in raw.items():
        src = s.get("source", "") or ""
        note = s.get("note", "") or ""
        text = "; ".join(t for t in (src, note) if t).replace("|", "/")
        lines.append(f"| `{name}` | {s['low']} | {s['base']} | {s['high']} | {s['unit']} | {s['kind']} | {text} |")
    return "\n".join(lines)


def fig_eclipse_season(sims):
    fig, ax = plt.subplots(figsize=(8, 4))
    shades = {550: FG, 650: "#D0D0D0", 800: "#A8A8A8", 1000: "#808080", 1200: "#5A5A5A", 1400: "#3A3A3A"}
    for h, sim in sims.items():
        y = sim["per_day_max_min"]
        ax.plot(range(1, len(y) + 1), y, color=shades[h], lw=2.2 if h == 650 else 1.2,
                label=f"{h} km" + (" (chosen)" if h == 650 else ""))
    ax.set_xlabel("Days from 1 July 2026 (06:00 node)")
    ax.set_ylabel("Longest eclipse that day (min)")
    ax.set_xlim(1, 365)
    ax.legend(frameon=False, fontsize=9, ncol=1, loc="upper right")
    ax.set_title("Dawn-dusk orbit: shadow comes only around the December solstice", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "eclipse_season.png", dpi=180)
    plt.close(fig)


def fig_mass(results):
    parts = [("Compute", "mass_compute_kg"), ("Solar array", "mass_array_kg"),
             ("Batteries", "mass_battery_kg"), ("Radiators", "mass_radiator_kg"),
             ("Power electronics", "mass_pmad_kg"), ("Structure etc.", "mass_structure_kg")]
    shades = ["#F2F2F2", "#C8C8C8", "#9E9E9E", "#747474", "#4F4F4F", "#2E2E2E"]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    labels = [LABEL[c] for c in CASES]
    left = [0.0] * 3
    for (label, key), col in zip(parts, shades):
        vals = [results[c].as_dict()[key] / 1000 for c in CASES]
        ax.barh(labels, vals, left=left, color=col, edgecolor=BG, label=label)
        left = [a + b for a, b in zip(left, vals)]
    for i, c in enumerate(CASES):
        ax.text(left[i] + 0.3, i, f"{results[c].kg_per_kw:.0f} kg/kW", va="center", color=FG)
    ax.set_xlabel("Module mass for 100 kW of compute (tonnes)")
    ax.invert_yaxis()
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title("Where the mass goes", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "mass_breakdown.png", dpi=180)
    plt.close(fig)


def fig_cost_vs_launch(raw):
    prices = [50 * 1.15 ** i for i in range(40)]
    prices = [p for p in prices if p <= 6000]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    styles = {"low": (MUTED, "--"), "base": (FG, "-"), "high": (MUTED, ":")}
    for c in CASES:
        v = case_values(raw, c)
        r = run(v)
        cost = [r.kg_per_kw * p / v["lifetime_years"] for p in prices]
        ax.plot(prices, cost, color=styles[c][0], ls=styles[c][1], lw=1.8,
                label=f"Orbit, {LABEL[c]} ({r.kg_per_kw:.0f} kg/kW)")
    g = [run(case_values(raw, c)).ground_usd_kw_yr for c in CASES]
    ax.axhspan(min(g), max(g), color="#2A2A2A", label="Ground data center (range)")
    ax.axhline(g[1], color=FG, lw=0.8, alpha=0.6)
    for p, name in [(3600, "Falcon 9 today"), (200, "Starship ~2035 (projection)")]:
        ax.axvline(p, color=MUTED, lw=0.6)
        ax.text(p * 1.05, 300, name, color=MUTED, fontsize=9, rotation=90, va="bottom")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Launch price ($/kg)")
    ax.set_ylabel("Cost per kW of compute per year ($)\nchips excluded on both sides")
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0.0, 1.0))
    ax.set_xlim(40, 7000)
    ax.set_title("Launch price decides it", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "cost_vs_launch_price.png", dpi=180)
    plt.close(fig)


def fig_tornado(base, rows, n=12):
    rows = rows[:n][::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, r in enumerate(rows):
        lo, hi = r["low"], r["high"]
        ax.barh(i, lo - base, left=base, color="#6A6A6A")
        ax.barh(i, hi - base, left=base, color=FG)
    ax.axvline(base, color=MUTED, lw=0.8)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["name"] for r in rows], fontsize=9)
    ax.set_xlabel("Break-even budget for launch + satellite build ($/kg)")
    ax.set_title(f"What moves the answer most (base {base:.0f} $/kg)", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "sensitivity_tornado.png", dpi=180)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    raw = load_inputs()
    res = {c: run(case_values(raw, c)) for c in CASES}
    pause = {c: run(case_values(raw, c), "pause") for c in CASES}
    base_be, rows = sensitivity(raw)
    fig_mass(res)
    fig_cost_vs_launch(raw)
    fig_tornado(base_be, rows)

    orbit_rows = []
    sims = {h: simulate_sso_year(h) for h in (550, 650, 800, 1000, 1200, 1400)}
    leo = beta_eclipse_minutes(550, 0.0)
    o = run(case_values(raw, "base", {"altitude_km": 550, "eclipse_max_min": leo}))
    orbit_rows.append(f"| Normal LEO, 550 km (worst β = 0) | {leo:.1f} | ~35 % of each orbit | {fmt(o.battery_kwh)} | {o.kg_per_kw:.1f} | {fmt(o.breakeven_launch_usd_kg)} |")
    for h, sim in sims.items():
        o = run(case_values(raw, "base", {"altitude_km": h, "eclipse_max_min": sim["max_eclipse_min"]}))
        tag = " (chosen)" if h == 650 else ""
        orbit_rows.append(f"| Dawn-dusk SSO, {h} km{tag} | {sim['max_eclipse_min']:.1f} | {sim['eclipse_days']} days, {sim['eclipse_hours_per_year']:.0f} h | {fmt(o.battery_kwh)} | {o.kg_per_kw:.1f} | {fmt(o.breakeven_launch_usd_kg)} |")
    fig_eclipse_season(sims)

    one = run(case_values(raw, "base", {"radiator_sides": 1, "radiator_sun_fraction": 0.0}))
    two = res["base"]
    radiator_rows = [
        f"| Two-sided deployed panel (base) | {two.radiator_flux_w_m2:.0f} | {fmt(two.radiator_area_m2)} | {two.kg_per_kw:.1f} | {fmt(two.breakeven_launch_usd_kg)} |",
        f"| One-sided panel, back to the Sun | {one.radiator_flux_w_m2:.0f} | {fmt(one.radiator_area_m2)} | {one.kg_per_kw:.1f} | {fmt(one.breakeven_launch_usd_kg)} |",
    ]

    def row(label, key, nd=0, d=res):
        return f"| {label} | " + " | ".join(fmt(d[c].as_dict()[key], nd) for c in CASES) + " |"

    md = [
        "# Eclipsa – Phase 2 results: one 100 kW module",
        "",
        "Generated by `python -m eclipsa.report` from [data/inputs.yaml](../data/inputs.yaml). Do not edit by hand.",
        "",
        "**Pessimistic** = every input on the side worse for orbit (the `low` column of inputs.yaml), **optimistic** = every input better for orbit (`high`).",
        "All-pessimistic and all-optimistic are bounds, not likely cases; the realistic answer is near base,",
        "and the sensitivity chart shows which inputs move it.",
        "",
        "## Battery mode (compute runs through every eclipse)",
        "",
        "| Output | Pessimistic | Base | Optimistic |",
        "|---|---|---|---|",
        row("Orbit period (min)", "period_min", 1),
        row("Solar array, BOL (kW)", "array_power_bol_kw", 0),
        row("Solar array area (m²)", "array_area_m2"),
        row("Battery, nameplate (kWh)", "battery_kwh"),
        row("Radiator temperature (K)", "radiator_temp_k"),
        row("Radiator net flux (W/m² of panel)", "radiator_flux_w_m2"),
        row("Radiator panel area (m²)", "radiator_area_m2"),
        row("Total mass (kg)", "mass_total_kg"),
        row("Mass per kW of compute (kg/kW)", "kg_per_kw", 1),
        row("Launch cost per kW-year ($)", "orbit_launch_usd_kw_yr"),
        row("Ground data center per kW-year ($, no chips)", "ground_usd_kw_yr"),
        row("Launch alone ÷ ground", "launch_to_ground_ratio", 1),
        row("Break-even: $/kg left for launch + build", "breakeven_launch_usd_kg"),
        "",
        "## Pause mode (compute stops in shadow, no large battery)",
        "",
        "| Output | Pessimistic | Base | Optimistic |",
        "|---|---|---|---|",
        row("Share of year computing", "availability", 2, pause),
        row("Mass per kW of compute (kg/kW)", "kg_per_kw", 1, pause),
        row("Break-even: $/kg left for launch + build", "breakeven_launch_usd_kg", 0, pause),
        "",
        "## Orbit choice (base inputs, battery mode)",
        "",
        "Orbit choice is a design decision, so it is compared here instead of being mixed into the uncertainty range.",
        "",
        "Eclipses come from the Phase 3 simulation (eclipsa/orbits.py, real Sun, year 2026); see docs/orbits.md.",
        "",
        "| Orbit | Longest eclipse (min) | Shadow per year | Battery (kWh) | kg/kW | Break-even $/kg |",
        "|---|---|---|---|---|---|",
    ] + orbit_rows + [
        "",
        "## Radiator design (base inputs)",
        "",
        "Published radiator sizes (IEEE Spectrum ~1.4 m² per 700 W; Turyshev ~2 500 m² per MW) match a one-sided panel in this model.",
        "A two-sided panel needs less than half the area, but has to be kept edge-on to the Sun and Earth to work this well.",
        "",
        "| Design | Net flux (W/m²) | Area for 100 kW (m²) | kg/kW | Break-even $/kg |",
        "|---|---|---|---|---|",
    ] + radiator_rows + [
        "",
        "## Charts",
        "",
        "![Eclipse season](eclipse_season.png)",
        "",
        "![Mass breakdown](mass_breakdown.png)",
        "",
        "![Cost vs launch price](cost_vs_launch_price.png)",
        "",
        "![Sensitivity](sensitivity_tornado.png)",
        "",
        "## Sensitivity (battery mode, break-even $/kg, one input moved at a time)",
        "",
        "| Input | At its pessimistic value | At its optimistic value |",
        "|---|---|---|",
    ] + [f"| `{r['name']}` | {fmt(r['low'])} | {fmt(r['high'])} |" for r in rows] + [
        "",
        "## Inputs used",
        "",
        inputs_table(raw),
        "",
    ]
    (OUT / "summary.md").write_text("\n".join(md), encoding="utf-8")
    print("base break-even $/kg:", round(base_be), "| top drivers:", ", ".join(r["name"] for r in rows[:5]))


if __name__ == "__main__":
    main()
