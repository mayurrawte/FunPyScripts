"""Rebuild the bundled stations dataset.

Merges two sources into ``src/indian_railway_stations/data/stations.json``:

1. datameet/railways ``stations.json`` (GeoJSON) -- enriched base with
   zone, state, address and coordinates. (CC-licensed, government-derived.)
2. The legacy ``stations-codes-with-name.json`` in this repo -- used only
   to backfill codes missing from the datameet set.

Usage:
    python scripts/build_dataset.py [path/to/datameet_stations.json]

If no path is given, the datameet file is downloaded.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

DATAMEET_URL = "https://raw.githubusercontent.com/datameet/railways/master/stations.json"
ROOT = Path(__file__).resolve().parent.parent
LEGACY = ROOT / "stations-codes-with-name.json"
OUT = ROOT / "src" / "indian_railway_stations" / "data" / "stations.json"


def clean(value):
    return value.strip() if isinstance(value, str) and value.strip() else None


def load_datameet(arg: str | None) -> list:
    if arg:
        text = Path(arg).read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(DATAMEET_URL, timeout=60) as resp:
            text = resp.read().decode("utf-8")
    return json.loads(text)["features"]


def build(datameet_features: list, legacy: dict) -> dict:
    merged: dict = {}
    for feature in datameet_features:
        props = feature.get("properties", {})
        code, name = clean(props.get("code")), clean(props.get("name"))
        # drop datameet placeholder rows such as "XX-BECE"
        if not code or not name or code.startswith("XX-"):
            continue
        if code == name and re.search(r"[^A-Z0-9]", code):
            continue
        geometry = feature.get("geometry") or {}
        coords = geometry.get("coordinates")
        lat = lng = None
        if coords and len(coords) == 2:
            lng, lat = coords[0], coords[1]
        merged[code] = {
            "code": code,
            "name": name,
            "zone": clean(props.get("zone")),
            "state": clean(props.get("state")),
            "address": clean(props.get("address")),
            "lat": lat,
            "lng": lng,
        }

    added = 0
    for code, name in legacy.items():
        code, name = clean(code), clean(name)
        if code and name and code not in merged:
            merged[code] = {
                "code": code, "name": name, "zone": None,
                "state": None, "address": None, "lat": None, "lng": None,
            }
            added += 1

    print(f"datameet stations: {len(datameet_features)}")
    print(f"legacy codes backfilled: {added}")
    print(f"total: {len(merged)}")
    return dict(sorted(merged.items()))


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    features = load_datameet(arg)
    legacy = json.loads(LEGACY.read_text(encoding="utf-8"))
    data = build(features, legacy)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
