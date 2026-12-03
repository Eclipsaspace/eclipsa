"""Phase 4 – which assumptions decide the answer?

python -m eclipsa.sensitivity
Writes results/sensitivity.md, results/sensitivity.json and four charts.

Three questions, three methods (equations in docs/sensitivity.md):
1. How sure is the answer?           Monte Carlo: every uncertain input drawn at once.
2. Which inputs matter most?         Sobol indices (Saltelli first-order, Jansen total), checked on
                                     the Ishigami function in tests/; Spearman rank as a cross-check.
3. What must be true for orbit to win?  Probability that orbit wins at a given launch + build price,
                                     and a map over the two strongest inputs.

Each uncertain input gets a triangular distribution: minimum and maximum = the pessimistic and
optimistic values in data/inputs.yaml, most likely value = base. Inputs are drawn independently.
Both are assumptions and are written down in docs/sensitivity.md.
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from eclipsa.model import case_values, load_inputs, run  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
FG, MUTED, BG = "#F2F2F2", "#8A8A8A", "#000000"
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": FG, "axes.labelcolor": FG, "axes.edgecolor": MUTED,
    "xtick.color": FG, "ytick.color": FG, "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
})
METRIC = "breakeven_launch_usd_kg"
SEED = 2026
FALCON9_USD_KG = 3600
# Design / siting choices, compared as scenarios instead of being mixed into the uncertainty
# (same rule as orbit choice in Phase 2): where the ground data center is decides its power price.
SCENARIO_INPUTS = ("ground_electricity_usd_kwh",)


# ---------- distributions ----------

def uncertain_names(raw, metric=METRIC):
    """Inputs with a range. launch_price_usd_kg does not enter the break-even budget, so it is left out."""
    skip = set(SCENARIO_INPUTS) | ({"launch_price_usd_kg"} if metric == METRIC else set())
    return [n for n, s in raw.items() if s["low"] != s["high"] and n not in skip]


def tri_ppf(u, a, c, b):
    """Inverse CDF of a triangular distribution on [a, b] with mode c (a ≤ c ≤ b)."""
    u = np.asarray(u, dtype=float)
    if b == a:
        return np.full_like(u, a)
    fc = (c - a) / (b - a)
    left = a + np.sqrt(u * (b - a) * (c - a))
    right = b - np.sqrt((1 - u) * (b - a) * (b - c))
    return np.where(u < fc, left, right)


def to_inputs(raw, names, U):
    """Map uniform samples U (n × k) to input values (n × k)."""
    X = np.empty_like(U)
    for j, n in enumerate(names):
        s = raw[n]
        lo, hi = sorted((s["low"], s["high"]))
        X[:, j] = tri_ppf(U[:, j], lo, s["base"], hi)
    return X


def evaluate(raw, names, X, metric=METRIC, mode="battery", fixed=None):
    base = case_values(raw, "base", fixed)
    y = np.empty(len(X))
    for i, row in enumerate(X):
        v = dict(base)
        v.update(zip(names, row))
        try:
            y[i] = getattr(run(v, mode), metric)
        except ValueError:        # radiator cannot reject heat: no design exists
            y[i] = np.nan
    return y


# ---------- 1. Monte Carlo ----------

def monte_carlo(raw, n=20000, seed=SEED, mode="battery", fixed=None):
    """fixed: scenario values for SCENARIO_INPUTS (default: their base values)."""
    rng = np.random.default_rng(seed)
    names = uncertain_names(raw)
    X = to_inputs(raw, names, rng.random((n, len(names))))
    return {
        "names": names, "X": X,
        "breakeven": evaluate(raw, names, X, METRIC, mode, fixed),
        "kg_per_kw": evaluate(raw, names, X, "kg_per_kw", mode, fixed),
    }


def comonotone(raw, n=2001, mode="battery", u=None):
    """Robustness check: all inputs move together (one shared draw, pessimistic → optimistic).

    Independent draws partly cancel each other; this is the other extreme, where they never do.
    """
    names = uncertain_names(raw)
    u = (np.arange(n) + 0.5) / n if u is None else np.asarray(u, dtype=float)
    U = np.column_stack([u if raw[nm]["low"] < raw[nm]["high"] else 1 - u for nm in names])
    return evaluate(raw, names, to_inputs(raw, names, U), METRIC, mode)


# ---------- 2. Sobol indices ----------

def sobol_indices(f, k, n=2 ** 16, seed=SEED, n_boot=200):
    """First-order (Saltelli 2010) and total (Jansen 1999) Sobol indices of f on the unit cube.

    f maps an (m × k) array of uniforms to m outputs. Cost: n·(k + 2) evaluations.
    Returns S1, ST and their 95 % bootstrap intervals (each k long, intervals k × 2).
    """
    rng = np.random.default_rng(seed)
    A, B = rng.random((n, k)), rng.random((n, k))
    AB = np.repeat(A[None, :, :], k, axis=0)
    for i in range(k):
        AB[i, :, i] = B[:, i]
    fA, fB = f(A), f(B)
    fAB = f(AB.reshape(k * n, k)).reshape(k, n)

    def est(idx):
        a, b, ab = fA[idx], fB[idx], fAB[:, idx]
        mean = np.mean(np.concatenate([a, b]))      # centring lowers the noise of S1
        a, b, ab = a - mean, b - mean, ab - mean
        var = np.var(np.concatenate([a, b]))
        s1 = np.mean(b * (ab - a), axis=1) / var
        st = 0.5 * np.mean((a - ab) ** 2, axis=1) / var
        return s1, st

    s1, st = est(np.arange(n))
    boots = [est(rng.integers(0, n, n)) for _ in range(n_boot)]
    s1_ci = np.percentile([b[0] for b in boots], [2.5, 97.5], axis=0).T
    st_ci = np.percentile([b[1] for b in boots], [2.5, 97.5], axis=0).T
    return s1, st, s1_ci, st_ci


def spearman(x, y):
    rx = np.argsort(np.argsort(x))
    ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


# ---------- 3. When does orbit win? ----------

def win_probability(breakeven, prices):
    """Share of Monte Carlo cases where launch + build at `price` $/kg is already cheap enough."""
    b = breakeven[~np.isnan(breakeven)]
    return np.array([(b >= p).mean() for p in prices])


def breakeven_map(raw, x_name, xs, y_name, ys, mode="battery"):
    """Break-even budget over a grid of two inputs, all others at base."""
    base = case_values(raw, "base")
    Z = np.empty((len(ys), len(xs)))
    for i, yv in enumerate(ys):
        for j, xv in enumerate(xs):
            Z[i, j] = getattr(run({**base, x_name: xv, y_name: yv}, mode), METRIC)
    return Z


# ---------- charts ----------

def fig_mc(be, base_be):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bins = np.logspace(np.log10(np.nanmin(be)), np.log10(np.nanmax(be)), 70)
    ax.hist(be[~np.isnan(be)], bins=bins, color="#9A9A9A")
    p10, p50, p90 = np.nanpercentile(be, [10, 50, 90])
    for x, lab, col in [(p10, "P10", MUTED), (p50, "median", FG), (p90, "P90", MUTED)]:
        ax.axvline(x, color=col, lw=1.2)
        ax.text(x * 1.04, ax.get_ylim()[1] * 0.92, f"{lab} {x:.0f}", color=col, fontsize=9)
    ax.axvline(base_be, color=FG, lw=0.8, ls=":")
    ax.set_xscale("log")
    ax.set_xlabel("Break-even budget for launch + satellite build ($/kg)")
    ax.set_ylabel("Monte Carlo cases")
    ax.set_title("How sure is the answer? 20 000 futures", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "mc_breakeven.png", dpi=180)
    plt.close(fig)


def fig_sobol(names, s1, st, st_ci, n=12):
    order = np.argsort(st)[::-1][:n][::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    y = np.arange(len(order))
    ax.barh(y, st[order], color="#5A5A5A", label="Total effect (with interactions)",
            xerr=np.abs(st_ci[order].T - st[order]), error_kw={"ecolor": MUTED, "lw": 0.8})
    ax.barh(y, np.clip(s1[order], 0, None), height=0.45, color=FG, label="Alone (first order)")
    ax.set_yticks(y)
    ax.set_yticklabels([names[i] for i in order], fontsize=9)
    ax.set_xlabel("Share of the uncertainty in the break-even budget (Sobol index)")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title("Which inputs decide the answer", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "sobol_indices.png", dpi=180)
    plt.close(fig)


def fig_win(prices, prob):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(prices, 100 * prob, color=FG, lw=2)
    for p, name in [(FALCON9_USD_KG, "Falcon 9 today (launch alone)"), (200, "Starship target ~200 (launch alone)")]:
        ax.axvline(p, color=MUTED, lw=0.6)
        ax.text(p * 1.05, 55, name, color=MUTED, fontsize=9, rotation=90, va="bottom")
    ax.set_xscale("log")
    ax.set_ylim(0, 100)
    ax.set_xlabel("Launch + satellite build price ($/kg)")
    ax.set_ylabel("Share of sampled cases\nwhere orbit is cheaper (%)")
    ax.set_title("At what price does orbit win?", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "win_probability.png", dpi=180)
    plt.close(fig)


def fig_map(xs, ys, Z, x_label, y_label, base_xy):
    from matplotlib.colors import LogNorm
    fig, ax = plt.subplots(figsize=(8, 4.8))
    pm = ax.pcolormesh(xs, ys, Z, cmap="Greys_r", norm=LogNorm(vmin=30, vmax=1000), shading="auto")
    levels = [100, 150, 200, 300, 500]
    cs = ax.contour(xs, ys, Z, levels=levels, colors=[MUTED, MUTED, FG, MUTED, MUTED], linewidths=1)
    ax.clabel(cs, fmt=lambda v: f"{v:.0f} $/kg", fontsize=8, colors=FG)
    ax.plot(*base_xy, "o", color=FG, ms=5)
    ax.annotate("base case", base_xy, xytext=(6, -12), textcoords="offset points", color=FG, fontsize=9)
    fig.colorbar(pm, ax=ax, label="Break-even ($/kg)")
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_title("What must be true: the two strongest inputs", loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "breakeven_map.png", dpi=180)
    plt.close(fig)


# ---------- report ----------

def main():
    OUT.mkdir(exist_ok=True)
    raw = load_inputs()
    base_be = getattr(run(case_values(raw, "base")), METRIC)

    mc = monte_carlo(raw)
    be, kg = mc["breakeven"], mc["kg_per_kw"]
    n_fail = int(np.isnan(be).sum())
    elec = raw["ground_electricity_usd_kwh"]
    scen = []
    for label, case in (("cheap power, 0.06 $/kWh", "low"), ("US industrial average, 0.086 $/kWh", "base"),
                        ("expensive power, 0.20 $/kWh", "high")):
        b = monte_carlo(raw, fixed={"ground_electricity_usd_kwh": elec[case]})["breakeven"]
        scen.append((label, [float(np.nanpercentile(b, q)) for q in (10, 50, 90)]))
    co = comonotone(raw)
    co_p = [float(np.nanpercentile(co, q)) for q in (10, 50, 90)]
    names = mc["names"]
    k = len(names)

    def f(U):
        return evaluate(raw, names, to_inputs(raw, names, U))
    s1, st, s1_ci, st_ci = sobol_indices(f, k)
    rho = [spearman(mc["X"][:, j], be) for j in range(k)]

    prices = np.logspace(np.log10(20), np.log10(5000), 200)
    prob = win_probability(be, prices)
    marks = {p: float(win_probability(be, [p])[0]) for p in (100, 200, 500, 1000, FALCON9_USD_KG)}

    order = list(np.argsort(st)[::-1])
    top_x, top_y = names[order[0]], names[order[1]]
    xs = np.linspace(*sorted((raw[top_x]["low"], raw[top_x]["high"])), 60)
    ys = np.linspace(*sorted((raw[top_y]["low"], raw[top_y]["high"])), 60)
    Z = breakeven_map(raw, top_x, xs, top_y, ys)

    fig_mc(be, base_be)
    fig_sobol(names, s1, st, st_ci)
    fig_win(prices, prob)
    fig_map(xs, ys, Z, f"{top_x} ({raw[top_x]['unit']})", f"{top_y} ({raw[top_y]['unit']})",
            (raw[top_x]["base"], raw[top_y]["base"]))

    p = lambda q: float(np.nanpercentile(be, q))  # noqa: E731
    kgp = lambda q: float(np.nanpercentile(kg, q))  # noqa: E731
    summary = {
        "base_breakeven_usd_kg": base_be,
        "mc_cases": len(be), "mc_infeasible": n_fail,
        "breakeven_p10_p50_p90": [p(10), p(50), p(90)],
        "kg_per_kw_p10_p50_p90": [kgp(10), kgp(50), kgp(90)],
        "breakeven_comonotone_p10_p50_p90": co_p,
        "electricity_scenarios": {lab: v for lab, v in scen},
        "win_probability": {str(k_): v for k_, v in marks.items()},
        "sobol": [{"name": names[i], "S1": float(s1[i]), "ST": float(st[i]),
                   "S1_ci": [float(x) for x in s1_ci[i]], "ST_ci": [float(x) for x in st_ci[i]],
                   "spearman": rho[i]} for i in order],
    }
    (OUT / "sensitivity.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")

    fmt = lambda x: f"{x:,.0f}".replace(",", " ")  # noqa: E731
    pct = lambda x: f"{100 * x:.0f} %"  # noqa: E731
    md = [
        "# Eclipsa – Phase 4: which assumptions decide the answer",
        "",
        "Generated by `python -m eclipsa.sensitivity` from [data/inputs.yaml](../data/inputs.yaml). Do not edit by hand.",
        "Method and its limits: [docs/sensitivity.md](../docs/sensitivity.md).",
        "",
        f"Metric: **break-even budget** – how many $ per kg launch *and* satellite build may cost together for one",
        "100 kW module (dawn-dusk orbit, 650 km, batteries through eclipses) to cost the same as a data center on the ground.",
        "Chips are left out on both sides.",
        "",
        "## 1. How sure is the answer",
        "",
        f"{fmt(len(be))} Monte Carlo cases, every uncertain input ({k}) drawn at once from a triangular distribution",
        f"(pessimistic … base … optimistic). Cases where no radiator design works: {n_fail}.",
        "",
        "| | P10 | Median | P90 | Base case |",
        "|---|---|---|---|---|",
        f"| Break-even ($/kg) | {fmt(p(10))} | {fmt(p(50))} | {fmt(p(90))} | {fmt(base_be)} |",
        f"| Break-even if all inputs move together ($/kg) | {fmt(co_p[0])} | {fmt(co_p[1])} | {fmt(co_p[2])} | {fmt(base_be)} |",
        f"| Mass (kg per kW of compute) | {kgp(10):.0f} | {kgp(50):.0f} | {kgp(90):.0f} | {run(case_values(raw, 'base')).kg_per_kw:.0f} |",
        "",
        "The ground data center pays the US industrial average for power here (0.086 $/kWh); other sites are in the",
        "scenario table below. The median is not exactly the base case because several ranges are lopsided (for example",
        "power electronics: 150 … 244 … 500 W/kg, structure 0.25 … 0.15 … 0.10), so random draws lean to one side.",
        "",
        "Independent draws partly cancel out, which makes the first row narrow. The second row is the opposite",
        "extreme, every input linked (for example, if space hardware stays heavy across the board). Neither is a",
        "hard bound; read the two rows together.",
        "",
        "### Where the ground data center stands",
        "",
        "Power price is a siting choice, so it is a scenario, not a random input.",
        "",
        "| Ground site | P10 | Median | P90 |",
        "|---|---|---|---|",
    ] + [f"| {lab} | {fmt(v[0])} | {fmt(v[1])} | {fmt(v[2])} |" for lab, v in scen] + [
        "",
        "![Monte Carlo](mc_breakeven.png)",
        "",
        "## 2. At what price does orbit win",
        "",
        "The model has no separate price for building the satellite, so the price below is launch *and* build together.",
        "Launch alone today costs about 3 600 $/kg (Falcon 9); Starship aims for about 200 $/kg, also launch alone.",
        "",
        "| Launch + build price ($/kg) | Share of sampled cases where orbit is cheaper |",
        "|---|---|",
    ] + [f"| {fmt(k_)}{' (Falcon 9 launch alone, today)' if k_ == FALCON9_USD_KG else ''} | {pct(v)} |"
         for k_, v in marks.items()] + [
        "",
        "![Win probability](win_probability.png)",
        "",
        "## 3. Which inputs decide it (Sobol indices)",
        "",
        "Total effect = share of the variance of the break-even budget that would disappear if this input were known exactly",
        "(including its interactions with other inputs). First order = the input alone. Where the two intervals overlap,",
        "no interaction is claimed. Spearman = rank correlation in the",
        "Monte Carlo sample (sign: + means a numerically higher value helps orbit).",
        "",
        "| Input | Total effect (95 % interval) | Alone (95 % interval) | Spearman | Kind |",
        "|---|---|---|---|---|",
    ] + [f"| `{names[i]}` | {st[i]:.3f} ({st_ci[i][0]:.3f} – {st_ci[i][1]:.3f}) | {s1[i]:.3f} ({s1_ci[i][0]:.3f} – {s1_ci[i][1]:.3f}) | {rho[i]:+.2f} | {raw[names[i]]['kind']} |"
         for i in order] + [
        "",
        f"Sum of first-order indices: {s1.sum():.2f} (1.00 would mean no interactions).",
        "",
        "![Sobol indices](sobol_indices.png)",
        "",
        "## 4. What must be true",
        "",
        f"Break-even budget over the two strongest inputs, `{top_x}` and `{top_y}`, all other inputs at base.",
        "",
        "![Break-even map](breakeven_map.png)",
        "",
    ]
    (OUT / "sensitivity.md").write_text("\n".join(md), encoding="utf-8")
    print("break-even P10/P50/P90:", [round(x) for x in summary["breakeven_p10_p50_p90"]],
          "| scen", [(l[:5], [round(x) for x in v]) for l, v in scen], "| infeasible", n_fail, "| comonotone", [round(x) for x in co_p], "| top ST:", ", ".join(f"{names[i]} {st[i]:.2f}" for i in order[:6]),
          "| sum S1", round(float(s1.sum()), 2), "| win@500", marks[500], "win@200", marks[200])


if __name__ == "__main__":
    main()
