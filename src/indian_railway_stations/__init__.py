"""Offline lookup for Indian Railways stations.

No network calls, no API key. All data is bundled and loaded lazily on
first use. See ``README.md`` for data provenance and licensing.
"""

from __future__ import annotations

import difflib
import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Dict, List, Optional

__all__ = [
    "Station",
    "get",
    "search",
    "all_stations",
    "by_zone",
    "by_state",
    "__version__",
]

__version__ = "0.1.0"


@dataclass(frozen=True)
class Station:
    """A single railway station.

    ``zone``, ``state``, ``address``, ``lat`` and ``lng`` are ``None`` for
    stations that exist in the legacy code list but not in the enriched
    open-data source.
    """

    code: str
    name: str
    zone: Optional[str] = None
    state: Optional[str] = None
    address: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None

    @property
    def has_location(self) -> bool:
        return self.lat is not None and self.lng is not None


@lru_cache(maxsize=1)
def _stations() -> Dict[str, Station]:
    raw = resources.files(__package__).joinpath("data/stations.json").read_text(
        encoding="utf-8"
    )
    data = json.loads(raw)
    return {code: Station(**row) for code, row in data.items()}


def get(code: str) -> Optional[Station]:
    """Return the station for an exact ``code`` (case-insensitive), or ``None``."""
    if not code:
        return None
    return _stations().get(code.strip().upper())


def all_stations() -> List[Station]:
    """Return every station, sorted by code."""
    return list(_stations().values())


def search(query: str, limit: int = 10) -> List[Station]:
    """Fuzzy-search stations by name.

    Exact and substring matches rank first, then close fuzzy matches.
    Returns up to ``limit`` stations, best match first.
    """
    if not query or not query.strip():
        return []
    q = query.strip().lower()
    stations = _stations()

    exact: List[Station] = []
    substring: List[Station] = []
    rest: Dict[str, str] = {}  # lowercased name -> code, for fuzzy pass

    for st in stations.values():
        name_l = st.name.lower()
        if name_l == q:
            exact.append(st)
        elif q in name_l:
            substring.append(st)
        else:
            rest[name_l] = st.code

    substring.sort(key=lambda s: len(s.name))

    results = exact + substring
    if len(results) >= limit:
        return results[:limit]

    remaining = limit - len(results)
    close = difflib.get_close_matches(q, rest.keys(), n=remaining, cutoff=0.6)
    results.extend(stations[rest[name_l]] for name_l in close)
    return results[:limit]


def by_zone(zone: str) -> List[Station]:
    """Return all stations in a railway ``zone`` (e.g. ``"NWR"``)."""
    if not zone:
        return []
    z = zone.strip().upper()
    return [s for s in _stations().values() if s.zone and s.zone.upper() == z]


def by_state(state: str) -> List[Station]:
    """Return all stations in a ``state`` (case-insensitive)."""
    if not state:
        return []
    s = state.strip().lower()
    return [st for st in _stations().values() if st.state and st.state.lower() == s]
