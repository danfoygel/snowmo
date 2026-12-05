#!/usr/bin/env python3
"""Validate the snowmobile catalog data in models/data/. See models/SCHEMA.md.

Usage: python3 models/validate.py [file.json ...]
With no arguments, validates every file listed in models/data/index.json.
Exits non-zero if any errors are found. Warnings don't fail the run.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

BRANDS = {"Ski-Doo", "Lynx", "Polaris", "Arctic Cat", "Taiga", "ENVO"}
SEGMENTS = {"trail", "crossover", "mountain", "utility", "touring", "youth", "stand-up", "snow-bike"}
ENGINE_TYPES = {"2-stroke", "4-stroke", "electric"}
REVERSE = {"electronic", "mechanical", "none", None}
MARKETS = {"US", "CA", "EU"}

NUM = (int, float)
# field: (allowed types, nullable)
FIELDS = {
    "id": (str, False),
    "brand": (str, False),
    "family": (str, False),
    "model": (str, False),
    "segment": (str, False),
    "engine": (str, False),
    "engine_type": (str, False),
    "turbo": (bool, False),
    "displacement_cc": (int, True),
    "hp": (int, True),
    "track_length_in": (NUM, False),
    "track_width_in": (NUM, True),
    "lug_height_in": (NUM, True),
    "ski_stance_in": (NUM, True),
    "overall_length_in": (NUM, True),
    "overall_width_in": (NUM, True),
    "overall_height_in": (NUM, True),
    "dry_weight_lb": (NUM, True),
    "fuel_gal": (NUM, True),
    "mpg": (NUM, True),
    "range_mi": (int, True),
    "top_speed_mph": (int, True),
    "seats": (int, False),
    "reverse": (str, True),
    "electric_start": (bool, True),
    "display": (str, True),
    "msrp_usd": (int, True),
    "msrp_cad": (int, True),
    "msrp_eur": (int, True),
    "eur_from": (bool, False),
    "spring_only": (bool, False),
    "markets": (list, False),
    "model_year": (int, False),
    "source_url": (str, False),
    "image": (str, True),
    "verified": (str, False),
    "notes": (str, True),
    "estimated": (dict, False),
}

# fields that may carry an estimate (see SCHEMA.md); prices are never estimated
ESTIMABLE = {"hp", "dry_weight_lb", "displacement_cc", "track_length_in", "track_width_in", "lug_height_in", "ski_stance_in",
             "overall_length_in", "overall_width_in", "overall_height_in", "fuel_gal", "mpg", "range_mi", "top_speed_mph"}

# field: (min, max) sanity ranges; outside is an error
RANGES = {
    "displacement_cc": (100, 1300),
    "hp": (3, 300),
    "track_length_in": (60, 175),
    "track_width_in": (8, 26),
    "lug_height_in": (0.5, 3.5),
    "ski_stance_in": (25, 48),
    "overall_length_in": (50, 170),
    "overall_width_in": (15, 60),
    "overall_height_in": (25, 75),
    "dry_weight_lb": (150, 900),
    "fuel_gal": (0.3, 15),
    "mpg": (5, 60),
    "range_mi": (5, 400),
    "top_speed_mph": (5, 150),
    "msrp_usd": (2500, 40000),
    "msrp_cad": (3000, 50000),
    "msrp_eur": (3000, 50000),
}


def is_type(value, types):
    # bool is a subclass of int; don't let True pass as a number
    if isinstance(value, bool) and bool not in (types if isinstance(types, tuple) else (types,)):
        return False
    return isinstance(value, types)


def check_row(row, where, errors, warnings):
    if not isinstance(row, dict):
        errors.append(f"{where}: row is not an object")
        return
    for key in row:
        if key not in FIELDS:
            errors.append(f"{where}: unknown field '{key}'")
    for key, (types, nullable) in FIELDS.items():
        if key not in row:
            errors.append(f"{where}: missing field '{key}'")
            continue
        v = row[key]
        if v is None:
            if not nullable:
                errors.append(f"{where}: '{key}' must not be null")
            continue
        if not is_type(v, types):
            errors.append(f"{where}: '{key}' has wrong type ({type(v).__name__})")
            continue
        if key in RANGES:
            lo, hi = RANGES[key]
            if not lo <= v <= hi:
                errors.append(f"{where}: '{key}'={v} outside {lo}–{hi}")

    g = row.get
    if g("id") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", g("id")):
        errors.append(f"{where}: id '{g('id')}' must be a lowercase slug")
    if g("brand") not in BRANDS:
        errors.append(f"{where}: brand '{g('brand')}' not in {sorted(BRANDS)}")
    if g("segment") not in SEGMENTS:
        errors.append(f"{where}: segment '{g('segment')}' not in {sorted(SEGMENTS)}")
    if g("engine_type") not in ENGINE_TYPES:
        errors.append(f"{where}: engine_type '{g('engine_type')}' not in {sorted(ENGINE_TYPES)}")
    if g("reverse") not in REVERSE:
        errors.append(f"{where}: reverse '{g('reverse')}' not in electronic/mechanical/none/null")
    if g("seats") not in (1, 2):
        errors.append(f"{where}: seats must be 1 or 2")
    if g("model_year") != 2027:
        warnings.append(f"{where}: model_year is {g('model_year')}, expected 2027")
    m = g("markets")
    if isinstance(m, list) and (not m or any(x not in MARKETS for x in m)):
        errors.append(f"{where}: markets must be a non-empty list of {sorted(MARKETS)}")
    img = g("image")
    if isinstance(img, str):
        if not re.fullmatch(r"img/[a-z0-9-]+\.webp", img):
            errors.append(f"{where}: image '{img}' must look like img/<slug>.webp")
        elif not (DATA.parent / img).is_file():
            errors.append(f"{where}: image file models/{img} not found")
    elif img is None:
        warnings.append(f"{where}: no image")
    if isinstance(g("source_url"), str) and not g("source_url").startswith("https://"):
        errors.append(f"{where}: source_url must start with https://")
    try:
        d = date.fromisoformat(g("verified") or "")
        if d > date.today():
            errors.append(f"{where}: verified date {d} is in the future")
    except ValueError:
        errors.append(f"{where}: verified must be YYYY-MM-DD")

    if g("engine_type") == "electric":
        if g("displacement_cc") is not None:
            errors.append(f"{where}: electric sled should have displacement_cc null")
        for k in ("fuel_gal", "mpg"):
            if g(k) is not None:
                errors.append(f"{where}: electric sled should have {k} null")
    else:
        if g("displacement_cc") is None:
            warnings.append(f"{where}: displacement_cc is null for a combustion engine")
        if g("mpg") is None:
            warnings.append(f"{where}: mpg is null for a combustion engine")
    if g("top_speed_mph") is None:
        warnings.append(f"{where}: top_speed_mph is null")
        fuel, mpg, rng = g("fuel_gal"), g("mpg"), g("range_mi")
        if all(isinstance(v, NUM) and not isinstance(v, bool) for v in (fuel, mpg)):
            want = 5 * round(fuel * mpg / 5)
            if rng != want:
                errors.append(f"{where}: range_mi should be fuel_gal × mpg rounded to 5 ({want}), got {rng}")
        elif rng is not None:
            errors.append(f"{where}: range_mi given without fuel_gal and mpg")
        est = g("estimated") if isinstance(g("estimated"), dict) else {}
        if rng is not None and ("mpg" in est or "fuel_gal" in est) and "range_mi" not in est:
            errors.append(f"{where}: range_mi is derived from an estimate, so list it in estimated")
    est = g("estimated")
    if isinstance(est, dict):
        for k, src in est.items():
            if k not in ESTIMABLE:
                errors.append(f"{where}: estimated['{k}'] is not an estimable field")
            elif g(k) is None:
                errors.append(f"{where}: estimated['{k}'] given but {k} is null")
            if not isinstance(src, str) or len(src.strip()) < 8:
                errors.append(f"{where}: estimated['{k}'] needs a source description")
    if g("msrp_usd") is None and g("msrp_cad") is None and g("msrp_eur") is None:
        warnings.append(f"{where}: sold in North America but has no price")
    if g("msrp_eur") is None and g("eur_from"):
        errors.append(f"{where}: eur_from is true but msrp_eur is null")
    if isinstance(m, list) and "US" in m and g("msrp_usd") is None:
        warnings.append(f"{where}: sold in US but msrp_usd is null")
    if g("segment") == "mountain" and isinstance(g("lug_height_in"), NUM) and g("lug_height_in") < 2:
        warnings.append(f"{where}: mountain sled with {g('lug_height_in')}\" lugs")
    if g("segment") == "trail" and isinstance(g("track_length_in"), NUM) and g("track_length_in") > 146:
        warnings.append(f"{where}: trail sled with {g('track_length_in')}\" track")

    # overall dimensions: all three or none, and consistent with the track and stance
    dims = [g(k) for k in ("overall_length_in", "overall_width_in", "overall_height_in")]
    if any(v is not None for v in dims) and any(v is None for v in dims):
        warnings.append(f"{where}: only some of overall length/width/height are given")
    length, width = dims[0], dims[1]
    track, stance = g("track_length_in"), g("ski_stance_in")
    if is_type(length, NUM) and is_type(track, NUM) and length < track / 2 + 15:
        errors.append(f"{where}: overall_length_in {length} is too short for a {track}\" track")
    if is_type(width, NUM) and is_type(stance, NUM) and width < stance:
        errors.append(f"{where}: overall_width_in {width} is narrower than the {stance}\" ski stance")


def main(argv):
    if argv:
        files = [Path(a) for a in argv]
    else:
        index = json.loads((DATA / "index.json").read_text())
        files = [DATA / f for f in index["files"]]

    errors, warnings, ids, total = [], [], {}, 0
    seen_config = {}
    for f in files:
        try:
            rows = json.loads(f.read_text())
        except (OSError, json.JSONDecodeError) as e:
            errors.append(f"{f.name}: cannot read: {e}")
            continue
        if not isinstance(rows, list):
            errors.append(f"{f.name}: top level must be an array")
            continue
        for i, row in enumerate(rows):
            where = f"{f.name}[{i}] {row.get('id', '?') if isinstance(row, dict) else ''}".strip()
            check_row(row, where, errors, warnings)
            if not isinstance(row, dict):
                continue
            rid = row.get("id")
            if rid in ids:
                errors.append(f"{where}: duplicate id (also {ids[rid]})")
            ids[rid] = where
            key = (row.get("brand"), row.get("model"), row.get("engine"), row.get("track_length_in"),
                   row.get("track_width_in"), row.get("lug_height_in"), row.get("seats"))
            if key in seen_config:
                warnings.append(f"{where}: same model/engine/track as {seen_config[key]}")
            seen_config[key] = where
        total += len(rows)

    for w in warnings:
        print("warn ", w)
    for e in errors:
        print("ERROR", e)
    print(f"\n{total} rows in {len(files)} file(s): {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
