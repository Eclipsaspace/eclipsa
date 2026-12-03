"""The calculator on eclipsa.space runs web/model.js. It must give the same numbers as eclipsa/model.py."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from eclipsa.model import case_values, load_inputs, run

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")


@pytest.mark.skipif(NODE is None, reason="node not installed")
@pytest.mark.parametrize("mode", ["battery", "pause"])
def test_js_model_matches_python(mode):
    raw = load_inputs()
    rng = np.random.default_rng(7)
    cases = []
    for _ in range(300):
        v = case_values(raw, "base")
        for n, s in raw.items():
            lo, hi = sorted((s["low"], s["high"]))
            if lo != hi:
                v[n] = float(rng.uniform(lo, hi))
        v["launch_price_usd_kg"] = float(rng.uniform(100, 5000))
        cases.append(v)
    script = (f"import {{ run }} from '{(ROOT / 'web' / 'model.js').as_uri()}';"
              "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{"
              f"console.log(JSON.stringify(JSON.parse(s).map(v=>run(v,'{mode}'))));}});")
    out = subprocess.run([NODE, "--input-type=module", "-e", script], input=json.dumps(cases),
                         capture_output=True, text=True, check=True).stdout
    js = json.loads(out)
    for v, j in zip(cases, js):
        py = run(v, mode).as_dict()
        for key, val in py.items():
            if key != "mode":
                assert j[key] == pytest.approx(val, rel=1e-9), key
