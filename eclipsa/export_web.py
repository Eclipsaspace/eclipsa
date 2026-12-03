"""Write web/data/model.json for the calculator on eclipsa.space:  python -m eclipsa.export_web

Inputs come straight from data/inputs.yaml; eclipses per altitude from the Phase 3 simulation.
"""
import json
from pathlib import Path

from eclipsa.model import load_inputs
from eclipsa.orbits import beta_eclipse_minutes, simulate_sso_year

ROOT = Path(__file__).resolve().parent.parent
ALTITUDES = (550, 650, 800, 1000, 1200, 1400)


def main():
    raw = load_inputs()
    inputs = {n: {k: s.get(k) for k in ("low", "base", "high", "unit", "kind", "source", "note")} for n, s in raw.items()}
    orbits = [{"label": "Normal LEO, 550 km (worst case)", "altitude_km": 550,
               "eclipse_max_min": round(beta_eclipse_minutes(550, 0.0), 2), "eclipse_annual_fraction": 0.35}]
    for h in ALTITUDES:
        sim = simulate_sso_year(h)
        orbits.append({"label": f"Dawn-dusk, {h} km", "altitude_km": h,
                       "eclipse_max_min": round(sim["max_eclipse_min"], 2),
                       "eclipse_annual_fraction": round(sim["eclipse_hours_per_year"] / 8760, 5)})
    out = ROOT / "web" / "data" / "model.json"
    out.write_text(json.dumps({"inputs": inputs, "orbits": orbits}, separators=(",", ":")), encoding="utf-8")
    print("wrote", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
