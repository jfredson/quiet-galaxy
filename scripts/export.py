#!/usr/bin/env python3
"""The Quiet Galaxy: turn the records in data/ into JSON for the website.

Plain Python, standard library only. Run from anywhere:

    python3 scripts/export.py                  write site/src/data/records.json
    python3 scripts/export.py --check          validate and print the counts, write nothing
    python3 scripts/export.py --out DIR        write the JSON somewhere else
    python3 scripts/export.py --data DIR       read a different data folder (for tests)
    python3 scripts/export.py --headline FILE  read the headline numbers from another file
    python3 scripts/export.py --public DIR     write the served copy of the headline file somewhere else

The records are read with the same loader and validator as scripts/compute.py, so the site can
never show a record that fails the schema: if validation fails, nothing is written and the
build stops. The site (site/) reads the JSON at build time. Nothing in the browser touches TOML.

What the JSON holds (widened 2026-10-16 for the first full version of the site, weekend step 6
of docs/2026-10-16-kickoff.md):

- the date and source version it was built from, and the counts of each kind of record, from
  the same loaded records the validator passed, so the site and the validator always agree;
- every factor in full (its estimates, range, revisions, claims to verify), with the
  explanations, publications and library entries that point at it gathered here, so a page
  never has to search the other records; the seven factors are listed in equation order with a
  placeholder for any whose record does not exist yet, so the equation page can show all seven;
- every explanation in full, grouped by family, with its library entries and publications and
  the explanations that list it as related gathered the same way;
- every library entry and every publication, the publications newest first by the date they
  were logged, which is the order the "story so far" page reads them in;
- the calculator's slider travel for each factor (how far the slider can go, not an estimate);
- the headline numbers, read from the output of `compute.py run` when it exists (see
  load_headline below), otherwise a plain reason that they are not computed yet;
- every weekly reading of the records against the news (data/readings/, docs/weekly-reading.md),
  newest first, each item carrying the record it read with its name and page, the publications it
  logged, and whether a flagged item has since been picked up; the latest reading's summary for the
  home page's strip; and each record's own readings, newest first, for its page. Added 2026-10-16
  with the weekly reading; the shape is The Belt Equation's `export_scans`, adapted.

Besides the JSON, the export copies the headline file as it stands into site/public/data/, so the
built site serves it unchanged at thequietgalaxy.com/data/headline.json (added 2026-10-17 at John's
ruling on the family's lessons review: every tracker's headline file is served from its own site as
well as from its repository). That copy is generated and not committed, like the JSON; `--public DIR`
puts it somewhere else.

The one-way links between records (docs/record-schema.md: a library entry names its
explanations, a publication names its factors, nothing links back) are turned into both-way
lists here, at build time, which is the arrangement the schema's decision 6 assumes.

Written 2026-10-16; widened the same day.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))

import compute  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TZ = ZoneInfo("America/Los_Angeles")

# Plain names for the seven factors, used on the equation page for a factor whose record does
# not exist yet. A record's own name replaces these as soon as it is written.
PLAIN_NAMES: dict[str, str] = {
    "star-formation": "How many stars are born in the galaxy each year",
    "planets": "The share of stars that have planets",
    "habitable-planets": "Planets per star that could support life",
    "life": "The share of those planets on which life starts",
    "intelligence": "The share of those on which life becomes intelligent",
    "detectable": "The share of intelligent species that make themselves detectable",
    "lifetime": "How long they stay detectable, in years",
}

# How far each slider on the calculator can travel, low to high, on a scale where every tenfold
# step is the same width. This is the slider's travel and nothing more: not an estimate, not a
# range the project uses. The ranges the project uses come from the factor records and are
# marked on the slider. The travel is wide enough to hold every published estimate the kickoff
# document lists, with room on each side.
SLIDERS: dict[str, tuple[float, float]] = {
    "star-formation": (0.1, 1000.0),
    "planets": (0.001, 1.0),
    "habitable-planets": (0.001, 100.0),
    "life": (1e-24, 1.0),
    "intelligence": (1e-9, 1.0),
    "detectable": (1e-4, 1.0),
    "lifetime": (10.0, 1e10),
}

# The three families in the order the explanations index shows them: the equation's own order,
# from "the factors before L are small" to "the silence is about us".
FAMILY_ORDER = ["never-there", "gone", "unseen"]
FAMILY_BLURBS: dict[str, str] = {
    "never-there": "Explanations that say the early pieces of the equation are small: planets like ours, "
                   "life, or intelligence are rarer than they look, so nobody else ever arose nearby.",
    "gone": "Explanations that say others arose but did not last: the last piece of the equation, how "
            "long a civilization stays detectable, is short.",
    "unseen": "Explanations that leave the equation alone and say the silence is about us: they are out "
              "there, and we cannot see them, have not looked properly, or are being kept from looking.",
}

LIBRARY_KIND_NAMES: dict[str, str] = {
    "book": "Book", "story": "Short story", "film": "Film", "television": "Television",
    "game": "Game", "video": "Video", "essay": "Essay",
}


def short_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def clean(value):
    """Make a record JSON-safe: dates become year-month-day text, private keys are dropped."""
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items() if not str(k).startswith("_")}
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, (dt.datetime, dt.date)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    return value


def text(value) -> str:
    return value.strip() if isinstance(value, str) else ""


SMALL_NUMBERS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
                 "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
                 "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def number_words(x: float) -> str:
    """A whole number up to 99 in words ("fifty", "twenty-two"); anything else as digits."""
    if float(x).is_integer() and 0 <= x < 100:
        n = int(x)
        if n < 20:
            return SMALL_NUMBERS[n]
        return TENS[n // 10] + ("" if n % 10 == 0 else "-" + SMALL_NUMBERS[n % 10])
    return f"{x:g}"


def range_words(rng: dict) -> tuple[str, str]:
    """(long, short) plain words for a range with no ends, the log-normal-rate shape: "a rate
    centered on one start per planet, spread over fifty orders of magnitude". Empty for the other
    shapes, whose words the site builds from low, high and the unit."""
    if rng.get("shape") != "log-normal-rate":
        return "", ""
    med = float(rng["median"])
    center = "one start per planet" if med == 1 else f"{med:g} starts per planet"
    spread = number_words(rng["spread_orders"])
    return (f"a rate centered on {center}, spread over {spread} orders of magnitude",
            f"centered on {center}, {spread} orders of magnitude wide")


# ---------------------------------------------------------------- the headline


def load_headline(data_dir: Path, path: Path | None) -> dict | None:
    """Read the headline numbers written by `compute.py run`, if they exist.

    `compute.py run` (Saturday session A, 2026-10-16) writes data/headline.json. This reads it
    (or --headline FILE) and keeps: median (detectable civilizations in the galaxy, the middle of
    the spread), alone_in_galaxy and alone_in_universe (0 to 1), runs, computed_on, mean,
    percentiles, any_range_first_pass, verify_open, the method block (runs, seed, independent
    draws, galaxy count, and its status line), life_sensitivity (the headline under each
    alternative for the chance life starts, for that factor's page), alone_universe_by_galaxies
    (the chance we are alone in the universe at a tenth of and ten times the galaxy count, for
    the method page's note on why the two chances are close),
    and the width of the argument from extremes.from_estimates (optimist and pessimist: N with
    every factor at its most hopeful and its most pessimistic published estimate) with the same
    from the ranges' ends beside it. The older key names alone_galaxy and alone_universe are
    accepted too. A file that lacks the median and the two chances is reported and ignored, so a
    half-written run never puts a number on the home page.
    """
    candidates = [path] if path else [data_dir / "headline.json", ROOT / "data" / "headline.json"]
    for cand in candidates:
        if cand is None or not cand.exists():
            continue
        try:
            raw = json.loads(cand.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"note: {cand} could not be read as the headline file ({e}); the headline is left uncomputed",
                  file=sys.stderr)
            return None
        # The run may nest its results; look one level down for the keys.
        src = raw.get("headline", raw) if isinstance(raw, dict) else {}
        aliases = {
            "median": ("median", "median_n", "n_median"),
            "alone_galaxy": ("alone_in_galaxy", "alone_galaxy", "p_alone_galaxy"),
            "alone_universe": ("alone_in_universe", "alone_universe", "p_alone_universe"),
            "mean": ("mean",),
            "runs": ("runs", "draws", "samples"),
            "computed_on": ("computed_on", "date", "run_on"),
            "seed": ("seed",),
            "note": ("note", "notes"),
            "percentiles": ("percentiles",),
            "any_range_first_pass": ("any_range_first_pass",),
            "verify_open": ("verify_open",),
            "life_sensitivity": ("life_sensitivity",),
            "alone_universe_by_galaxies": ("alone_in_universe_by_galaxy_count",),
        }
        out: dict = {}
        for key, names in aliases.items():
            for n in names:
                if n in src and src[n] is not None:
                    out[key] = src[n]
                    break
        extremes = src.get("extremes") or {}
        from_estimates = extremes.get("from_estimates") or {}
        from_ranges = extremes.get("from_ranges") or {}
        if "optimist" in from_estimates and "pessimist" in from_estimates:
            out["optimist"] = from_estimates["optimist"]
            out["pessimist"] = from_estimates["pessimist"]
        elif "optimist" in src and "pessimist" in src:
            out["optimist"], out["pessimist"] = src["optimist"], src["pessimist"]
        if "optimist" in from_ranges and "pessimist" in from_ranges:
            out["optimist_from_ranges"] = from_ranges["optimist"]
            out["pessimist_from_ranges"] = from_ranges["pessimist"]
        method = src.get("method") or {}
        if isinstance(method, dict):
            out["method"] = {k: method[k] for k in ("after", "runs", "seed", "independent_draws", "galaxies", "status") if k in method}
            if "runs" not in out and "runs" in method:
                out["runs"] = method["runs"]
            if "seed" not in out and "seed" in method:
                out["seed"] = method["seed"]
        if not all(k in out for k in ("median", "alone_galaxy", "alone_universe")):
            print(f"note: {cand} has no median, alone_galaxy and alone_universe; the headline is left uncomputed",
                  file=sys.stderr)
            return None
        out["available"] = True
        out["file"] = str(cand.relative_to(ROOT)) if cand.is_relative_to(ROOT) else str(cand)
        # Where the file was read from, for the copy the site serves; dropped from the JSON by main.
        out["_source"] = str(cand)
        if isinstance(out.get("computed_on"), str) is False and "computed_on" in out:
            out["computed_on"] = str(out["computed_on"])
        return out
    return None


# ---------------------------------------------------------------- the export


def build_export(loaded: dict, headline: dict | None = None) -> dict:
    records = loaded["records"]
    by_kind: dict[str, list[dict]] = {k: [] for k in compute.RECORD_KINDS}
    for r in records:
        by_kind[r["_kind"]].append(r)
    factors_by_id = {f["id"]: f for f in by_kind["factor"]}
    explanations_by_id = {e["id"]: e for e in by_kind["explanation"]}
    publications_by_id = {p["id"]: p for p in by_kind["publication"]}

    # ---- back-links, gathered once
    pubs_for_factor: dict[str, set[str]] = {k: set() for k in compute.FACTORS}
    pubs_for_explanation: dict[str, set[str]] = {k: set() for k in explanations_by_id}
    for p in by_kind["publication"]:
        for f in p.get("factors") or []:
            pubs_for_factor.setdefault(f, set()).add(p["id"])
        for e in p.get("explanations") or []:
            pubs_for_explanation.setdefault(e, set()).add(p["id"])
    for f in by_kind["factor"]:
        for e in f.get("estimate") or []:
            if e.get("publication"):
                pubs_for_factor[f["id"]].add(e["publication"])
        for s in (f.get("range") or {}).get("sources") or []:
            pubs_for_factor[f["id"]].add(s)
        for rev in f.get("revision") or []:
            if rev.get("publication"):
                pubs_for_factor[f["id"]].add(rev["publication"])

    library_for_factor: dict[str, set[str]] = {k: set() for k in compute.FACTORS}
    library_for_explanation: dict[str, set[str]] = {k: set() for k in explanations_by_id}
    for item in by_kind["library"]:
        for f in item.get("factors") or []:
            library_for_factor.setdefault(f, set()).add(item["id"])
        for e in item.get("explanations") or []:
            library_for_explanation.setdefault(e, set()).add(item["id"])

    explanations_for_factor: dict[str, list[dict]] = {k: [] for k in compute.FACTORS}
    related_in: dict[str, set[str]] = {k: set() for k in explanations_by_id}
    for e in by_kind["explanation"]:
        for b in e.get("bears_on") or []:
            explanations_for_factor.setdefault(b["factor"], []).append(
                {"id": e["id"], "name": e["name"], "family": e["family"], "direction": b["direction"]})
        for r in e.get("related") or []:
            related_in.setdefault(r, set()).add(e["id"])

    # Which revisions name each publication (the "moved a range" cross-check, schema rule 9).
    revisions_for_pub: dict[str, list[dict]] = {k: [] for k in publications_by_id}
    for f in by_kind["factor"]:
        for rev in f.get("revision") or []:
            if rev.get("publication") in revisions_for_pub:
                revisions_for_pub[rev["publication"]].append({
                    "factor": f["id"], "factor_name": f["name"], "date": rev["date"].isoformat(),
                    "field": rev["field"], "old": rev["old"], "new": rev["new"], "why": text(rev["why"]),
                })

    def pub_brief(pid: str) -> dict:
        p = publications_by_id.get(pid)
        if not p:
            return {"id": pid, "title": pid, "date": "", "added_on": "", "authors": [], "moved_range": False,
                    "path": f"/about/#{pid}"}
        return {"id": p["id"], "title": p["title"], "date": p["date"], "added_on": p["added_on"].isoformat(),
                "authors": list(p.get("authors") or []), "moved_range": bool(p.get("moved_range")),
                "link": p.get("link", ""), "path": f"/about/#{p['id']}"}

    def pub_sort_key(pid: str):
        p = publications_by_id.get(pid)
        return (p["added_on"].isoformat() if p else "", p["date"] if p else "")

    def library_brief(lid: str) -> dict:
        item = next((x for x in by_kind["library"] if x["id"] == lid), None)
        if not item:
            return {"id": lid, "title": lid, "maker": "", "year": 0, "kind": "", "kind_name": "", "path": f"/library/#{lid}"}
        return {"id": item["id"], "title": item["title"], "maker": item["maker"], "year": item["year"],
                "kind": item["kind"], "kind_name": LIBRARY_KIND_NAMES.get(item["kind"], item["kind"]),
                "path": f"/library/#{item['id']}"}

    def explanation_brief(eid: str) -> dict:
        e = explanations_by_id.get(eid)
        if not e:
            return {"id": eid, "name": eid, "family": "", "path": f"/explanations/{eid}/"}
        return {"id": e["id"], "name": e["name"], "family": e["family"], "family_name": compute.FAMILIES[e["family"]],
                "summary": text(e["summary"]), "path": f"/explanations/{e['id']}/"}

    def factor_brief(fid: str) -> dict:
        order, symbol, unit = compute.FACTORS[fid]
        f = factors_by_id.get(fid)
        return {"id": fid, "order": order, "symbol": symbol, "unit": unit,
                "name": f["name"] if f else PLAIN_NAMES[fid], "exists": f is not None,
                "path": f"/factors/{fid}/"}

    # ---- the seven factors, in equation order, with a placeholder for any not yet written
    factors = []
    for fid in compute.FACTOR_ORDER:
        order, symbol, unit = compute.FACTORS[fid]
        f = factors_by_id.get(fid)
        base = {
            "id": fid, "order": order, "symbol": symbol, "unit": unit, "exists": f is not None,
            "name": f["name"] if f else PLAIN_NAMES[fid], "path": f"/factors/{fid}/",
            "file": f"data/factors/{fid}.toml" if f else None,
            "slider": {"low": SLIDERS[fid][0], "high": SLIDERS[fid][1]},
            "explanations": sorted(explanations_for_factor.get(fid, []), key=lambda x: x["name"]),
            "publications": [pub_brief(p) for p in sorted(pubs_for_factor.get(fid, set()), key=pub_sort_key, reverse=True)],
            "library": [library_brief(l) for l in sorted(library_for_factor.get(fid, set()))],
        }
        if f is None:
            base.update({"description": "", "what_would_move_this": "", "estimates": [], "range": None,
                         "revisions": [], "verify": [], "notes": ""})
            factors.append(base)
            continue
        rng = f["range"]
        estimates = []
        for e in f.get("estimate") or []:
            est = clean(dict(e))
            est["source"] = text(est.get("source"))
            est["method"] = text(est.get("method"))
            if est.get("publication"):
                est["publication_brief"] = pub_brief(est["publication"])
            estimates.append(est)
        base.update({
            "description": text(f["description"]),
            "what_would_move_this": text(f["what_would_move_this"]),
            "estimates": estimates,
            "range": {
                # low and high are the range's ends; for the shape with no ends (log-normal-rate)
                # they are display conveniences from compute.range_ends, and words carries the
                # plain description the site shows instead.
                "low": compute.range_ends(rng)[0], "high": compute.range_ends(rng)[1],
                "shape": rng["shape"], "status": rng["status"],
                "median": rng.get("median"), "spread_orders": rng.get("spread_orders"),
                "middle": compute.range_middle(rng),
                "words": range_words(rng)[0], "short": range_words(rng)[1],
                "set_on": rng["set_on"].isoformat(), "why": text(rng["why"]),
                "sources": [pub_brief(s) for s in rng.get("sources") or []],
            },
            "revisions": [dict(clean(rev), why=text(rev.get("why")),
                               publication_brief=pub_brief(rev["publication"]) if rev.get("publication") else None)
                          for rev in (f.get("revision") or [])],
            "verify": list(f.get("verify") or []),
            "notes": text(f.get("notes")),
        })
        factors.append(base)

    # ---- the explanations, in full, and the three families
    explanations = []
    for e in sorted(by_kind["explanation"], key=lambda r: r["name"].lower()):
        explanations.append({
            "id": e["id"], "name": e["name"], "family": e["family"],
            "family_name": compute.FAMILIES[e["family"]], "path": f"/explanations/{e['id']}/",
            "file": f"data/explanations/{e['id']}.toml",
            "proposed_by": e["proposed_by"], "proposed_in": e["proposed_in"],
            "proposed_source": text(e.get("proposed_source")),
            "summary": text(e["summary"]), "body": text(e["body"]),
            "standing": text(e.get("standing")),
            "would_strengthen": text(e["would_strengthen"]), "would_weaken": text(e["would_weaken"]),
            "bears_on": [dict(b, **factor_brief(b["factor"])) for b in e["bears_on"]],
            "related": [explanation_brief(r) for r in e.get("related") or []],
            "related_in": [explanation_brief(r) for r in sorted(related_in.get(e["id"], set()))
                           if r not in (e.get("related") or [])],
            "library": [library_brief(l) for l in sorted(library_for_explanation.get(e["id"], set()))],
            "publications": [pub_brief(p) for p in sorted(pubs_for_explanation.get(e["id"], set()),
                                                          key=pub_sort_key, reverse=True)],
            "verify": list(e.get("verify") or []),
            "notes": text(e.get("notes")),
        })
    families = [{
        "key": k, "name": compute.FAMILIES[k], "blurb": FAMILY_BLURBS[k],
        "count": sum(1 for e in explanations if e["family"] == k),
        "explanations": [x["id"] for x in explanations if x["family"] == k],
    } for k in FAMILY_ORDER]

    # ---- the library, by title
    library = []
    for item in sorted(by_kind["library"], key=lambda r: r["title"].lower()):
        library.append({
            "id": item["id"], "title": item["title"], "maker": item["maker"], "year": item["year"],
            "kind": item["kind"], "kind_name": LIBRARY_KIND_NAMES.get(item["kind"], item["kind"]),
            "path": f"/library/#{item['id']}", "file": f"data/library/{item['id']}.toml",
            "explanations": [explanation_brief(x) for x in item.get("explanations") or []],
            "factors": [factor_brief(x) for x in item.get("factors") or []],
            "how": text(item["how"]), "worth_the_time": text(item["worth_the_time"]),
            "link": item.get("link", ""),
            "verify": list(item.get("verify") or []), "notes": text(item.get("notes")),
        })
    library_kinds = [{"key": k, "name": LIBRARY_KIND_NAMES[k], "count": sum(1 for x in library if x["kind"] == k)}
                     for k in LIBRARY_KIND_NAMES if any(x["kind"] == k for x in library)]

    # ---- the publications log, newest logged first, then newest published first
    publications = []
    for p in sorted(by_kind["publication"], key=lambda r: (r["added_on"].isoformat(), r["date"]), reverse=True):
        publications.append({
            "id": p["id"], "date": p["date"], "added_on": p["added_on"].isoformat(),
            "authors": list(p["authors"]), "title": p["title"], "venue": p["venue"], "link": p["link"],
            "finding": text(p["finding"]), "path": f"/about/#{p['id']}", "file": f"data/papers/{p['id']}.toml",
            "factors": [factor_brief(x) for x in p.get("factors") or []],
            "explanations": [explanation_brief(x) for x in p.get("explanations") or []],
            "moved_range": bool(p["moved_range"]),
            "revisions": revisions_for_pub.get(p["id"], []),
            "verify": list(p.get("verify") or []), "notes": text(p.get("notes")),
        })
    story_totals = {
        "entries": len(publications),
        "moved": sum(1 for p in publications if p["moved_range"]),
        "held": sum(1 for p in publications if not p["moved_range"]),
        "days": len({p["added_on"] for p in publications}),
    }

    # ---- the weekly readings (docs/weekly-reading.md), newest first
    readings, readings_by_record, waiting = export_readings(by_kind["reading"], factors_by_id, explanations_by_id, pub_brief)
    latest = readings[0] if readings else None

    # ---- the headline
    have = {f["id"] for f in factors if f["exists"]}
    if headline:
        head = dict(headline)
    else:
        n = len(have)
        if n < len(compute.FACTORS):
            reason = (f"The numbers are not computed yet: {n} of the seven pieces {'has' if n == 1 else 'have'} "
                      f"the published estimates written up so far, and the calculation needs all seven.")
        else:
            reason = ("The numbers are not computed yet: all seven pieces are written up, and the calculation "
                      "has not been run against them.")
        head = {"available": False, "reason": reason}

    return {
        "exported_on": dt.datetime.now(TZ).date().isoformat(),
        "commit": short_commit(),
        "counts": {
            "factors": len(have), "factors_expected": len(compute.FACTORS),
            "explanations": len(explanations), "library": len(library),
            "publications": len(publications), "retired": len(loaded.get("retired") or []),
            "verify": sum(len(r.get("verify") or []) for r in records),
            "estimates": sum(len(f["estimates"]) for f in factors),
        },
        "headline": head,
        # The latest weekly reading of the records against the news, for the strip on the home
        # page (tracker pattern, rule 5.2), or null until the first has run. The full list is
        # under "readings"; each record's own readings are under "readings_by_record".
        "reading": {k: latest[k] for k in ("id", "date", "ran_at", "run_by", "records_read", "searches",
                                           "counts", "moved", "open_flags", "path", "file")} if latest else None,
        "readings": readings,
        "readings_by_record": readings_by_record,
        "readings_waiting": waiting,
        "readings_counts": {
            "readings": len(readings),
            "items": sum(len(r["items"]) for r in readings),
            "waiting": len(waiting),
            "by_hand": sum(1 for r in readings if r["run_by"] == "hand"),
        },
        "factors": factors,
        "families": families,
        "explanations": explanations,
        "library": library,
        "library_kinds": library_kinds,
        "publications": publications,
        "story_totals": story_totals,
        "retired": clean(list(loaded.get("retired") or [])),
    }


# ---------------------------------------------------------------- the weekly readings

VERDICT_ORDER = ["moved", "flagged", "noted", "quiet"]


def export_readings(raw: list[dict], factors_by_id: dict, explanations_by_id: dict, pub_brief) -> tuple[list[dict], dict, list[dict]]:
    """The weekly readings as the site reads them (docs/weekly-reading.md; the shape is The Belt
    Equation's export_scans, adapted).

    Returns the readings newest first, each item carrying the record it read (kind, name, page,
    family or place in the equation), the publications it logged as briefs, and `picked_up` on a
    flagged item that something has since taken off John's list; `by_record`, every record's own
    readings newest first, for its page; and `waiting`, the flagged items nothing has picked up. A
    flagged item counts as picked up when a later reading reads the record again, or when the
    factor carries a revision dated on or after the reading whose reason names the reading's date
    (the Belt Equation's rule of 2026-10-12)."""
    readings = []
    for r in sorted(raw, key=lambda x: (x["date"].isoformat(), x["id"]), reverse=True):
        items = []
        for it in r.get("item") or []:
            rid = it["record"]
            if rid in factors_by_id:
                f = factors_by_id[rid]
                order, symbol, unit = compute.FACTORS[rid]
                who = {"kind": "factor", "name": f["name"], "path": f"/factors/{rid}/", "order": order,
                       "symbol": symbol, "family": None, "family_name": "The seven pieces"}
            else:
                e = explanations_by_id[rid]
                who = {"kind": "explanation", "name": e["name"], "path": f"/explanations/{rid}/", "order": None,
                       "symbol": None, "family": e["family"], "family_name": compute.FAMILIES[e["family"]]}
            items.append({
                "record": rid, **who,
                "verdict": it["verdict"],
                "queries": [q.strip() for q in it.get("queries") or []],
                "reused": [x.strip() for x in it.get("reused") or []],
                "found": text(it.get("found")),
                "sources": [x.strip() for x in it.get("sources") or []],
                "publications": [pub_brief(pid) for pid in it.get("publications") or []],
                "for_john": text(it.get("for_john")) or None,
                "picked_up": None,
            })
        counts = {v: sum(1 for it in items if it["verdict"] == v) for v in VERDICT_ORDER}
        readings.append({
            "id": r["id"], "date": r["date"].isoformat(), "ran_at": r["ran_at"], "run_by": r["run_by"],
            "window": text(r.get("window")), "records_read": r["records_read"], "searches": r["searches"],
            "commit_before": r["commit_before"], "notes": text(r.get("notes")),
            "pages_opened": text(r.get("pages_opened")), "limits": text(r.get("limits")),
            "journals_checked": text(r.get("journals_checked")),
            "file": f"data/readings/{r['id']}.toml", "path": f"/reading/#{r['id']}",
            "counts": counts,
            "moved": [{"record": it["record"], "name": it["name"], "path": it["path"]} for it in items if it["verdict"] == "moved"],
            "items": items,
        })

    def ruled_on_the_record(rid: str, reading_date: str):
        f = factors_by_id.get(rid)
        for rev in (f.get("revision") or []) if f else []:
            rev_date = rev["date"].isoformat()
            if rev_date >= reading_date and reading_date in " ".join(str(rev.get(k) or "") for k in ("why", "new")):
                return rev_date
        return None

    waiting = []
    for r in readings:
        for it in r["items"]:
            if it["verdict"] != "flagged":
                continue
            later = sorted(x["date"] for x in readings if x["date"] > r["date"] and any(y["record"] == it["record"] for y in x["items"]))
            candidates = []
            ruled = ruled_on_the_record(it["record"], r["date"])
            if ruled:
                candidates.append((ruled, "a ruling recorded on the record"))
            if later:
                candidates.append((later[0], "a later reading"))
            if candidates:
                on, how = min(candidates)
                it["picked_up"] = {"on": on, "how": how}
            else:
                waiting.append({"reading_date": r["date"], "reading_path": r["path"], "run_by": r["run_by"], **it})
        r["open_flags"] = sum(1 for it in r["items"] if it["verdict"] == "flagged" and not it["picked_up"])

    by_record: dict[str, list[dict]] = {}
    for r in readings:
        for it in r["items"]:
            by_record.setdefault(it["record"], []).append({
                "date": r["date"], "run_by": r["run_by"], "file": r["file"], "path": r["path"],
                "verdict": it["verdict"], "found": it["found"], "sources": it["sources"],
                "publications": it["publications"], "for_john": it["for_john"], "picked_up": it["picked_up"],
            })
    return readings, by_record, waiting


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the site's JSON from the records in data/.")
    parser.add_argument("--data", default=str(ROOT / "data"))
    parser.add_argument("--out", default=str(ROOT / "site" / "src" / "data"))
    parser.add_argument("--headline", default=None,
                        help="the JSON written by `compute.py run` (default: data/headline.json if it exists)")
    parser.add_argument("--public", default=str(ROOT / "site" / "public" / "data"),
                        help="where the copy of the headline file the site serves is written (default: site/public/data)")
    parser.add_argument("--check", action="store_true", help="validate and print counts, write nothing")
    args = parser.parse_args(argv)

    data_dir = Path(args.data).resolve()
    try:
        loaded = compute.load_and_validate(data_dir)
    except compute.RecordError as e:
        print("The records do not pass validation; nothing written:", file=sys.stderr)
        for line in str(e).splitlines():
            print(f"  - {line}", file=sys.stderr)
        return 1

    headline = load_headline(data_dir, Path(args.headline).resolve() if args.headline else None)
    headline_source = Path(headline.pop("_source")) if headline and "_source" in headline else None
    export = build_export(loaded, headline)
    c = export["counts"]
    rc = export["readings_counts"]
    print(f"{c['factors']} of {c['factors_expected']} factors ({c['estimates']} published estimates), "
          f"{c['explanations']} explanations, {c['library']} library entries, {c['publications']} publications; "
          f"{c['verify']} claim(s) to verify; headline {'computed' if export['headline']['available'] else 'not computed'}; "
          f"{rc['readings']} weekly reading(s), {rc['waiting']} flagged item(s) waiting; "
          f"version {export['commit'] or 'unknown'}")
    if args.check:
        return 0
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    (out / "records.json").write_text(json.dumps(export, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out / 'records.json'}")
    # The headline file, byte for byte, where Astro copies public/ into the built site: the same
    # file as in the repository, served at /data/headline.json. A stale copy from an earlier run
    # is removed when there is no headline to serve, so the site never serves old numbers.
    public = Path(args.public).resolve()
    served = public / "headline.json"
    if headline_source is not None:
        public.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(headline_source, served)
        print(f"wrote {served} (a copy of {headline_source.relative_to(ROOT) if headline_source.is_relative_to(ROOT) else headline_source}, served at /data/headline.json)")
    elif served.exists():
        served.unlink()
        print(f"removed {served}: no headline to serve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
