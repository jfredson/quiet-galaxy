#!/usr/bin/env python3
"""Check the figures behind the map at /searched/ (data/search-map.json).

    python3 scripts/test_search_map.py

Every search must name a paper in the publications log, the distance in words must agree with the
one drawn, the stops must grow in strength, and the first stop, which no paper states, must be what
the inverse-square law gives from the second.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "search-map.json").read_text(encoding="utf-8"))
stops, others = D["strengths"], D["others"]

for s in stops + others:
    assert (ROOT / "data" / "papers" / f"{s['paper']}.toml").exists(), f"{s['id']}: no paper {s['paper']}"
    assert s["source"].startswith("https://"), s["id"]
    if s["reach_pc"] is not None:
        said = float(re.match(r"[\d,.]+", s["reach"]).group().replace(",", ""))
        drawn = s["reach_pc"] * D["scale"]["light_years_per_parsec"]
        assert abs(said - drawn) / drawn < 0.03, f"{s['id']}: says {said}, draws {drawn:.4g} light-years"

assert [s["watts"] for s in stops] == sorted(s["watts"] for s in stops), "stops out of order"
first, second = stops[:2]
worked = second["reach_pc"] * (first["watts"] / second["watts"]) ** 0.5
assert abs(first["reach_pc"] - worked) / worked < 0.01, f"first stop should reach {worked:.4f} parsecs"
print(f"OK: {len(stops)} strengths and {len(others)} other searches on the map")
