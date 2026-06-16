# indian-railway-stations

Offline lookup for Indian Railways stations — **code, name, zone, state and
GPS coordinates** for ~9,200 stations. No API key, no network calls, no
rate limits. Everything ships in the package.

There is no official, free, public station-code API from Indian Railways /
IRCTC / CRIS; the convenient third-party APIs are paid or rate-limited, and
the open datasets are raw files you have to load and search yourself. This
package is the small ergonomics layer on top of that open data: `pip install`
and look things up.

## Install

```bash
pip install indian-railway-stations
```

(Or from a clone: `pip install -e .`)

## Usage

```python
import indian_railway_stations as irs

# exact lookup by code (case-insensitive)
st = irs.get("NDLS")
st.name        # 'NEW DELHI'
st.lat, st.lng # 28.642314, 77.220004
st.has_location  # True

# fuzzy / substring search by name (handles typos)
irs.search("mumbai cst")      # -> [Station(code='CSTM', ...), ...]
irs.search("hawrah")          # typo for Howrah still matches

# filter by railway zone or state
irs.by_zone("NWR")            # all North Western Railway stations
irs.by_state("Kerala")

irs.all_stations()            # every station, sorted by code
```

Every result is a frozen `Station` dataclass:

```python
Station(code, name, zone, state, address, lat, lng)
```

`zone`, `state`, `address` and the coordinates are `None` for the small set
of stations that exist in the legacy code list but not in the enriched
open-data source. Use `station.has_location` to check for coordinates.

## Data

| Field | Coverage |
|-------|----------|
| code, name | ~9,200 (all) |
| coordinates | ~8,700 |
| zone / state / address | partial (from open data) |

### Sources & licensing

- **Enriched base** (zone, state, address, coordinates):
  [datameet/railways](https://github.com/datameet/railways), CC-licensed and
  government-derived.
- **Legacy code list**: the original `stations-codes-with-name.json` in this
  repo, used to backfill codes missing from the datameet set.

Rebuild the bundled dataset at any time:

```bash
python scripts/build_dataset.py            # downloads the latest source
python scripts/build_dataset.py local.json # or use a local copy
```

## Development

```bash
pip install -e .
pip install pytest && pytest
```

---

## Archive: original FunPyScripts

This repo began as a collection of one-off Python 2 web-scraping scripts
(`GetOldSongs.py`, `YoutubeRelatedSongs.py`, `RGPV_ResultList.py`,
`RailStationsWithCodes.py`). They target websites that no longer exist and do
not run on modern Python; they are kept only for history. The railway-station
data those scripts collected is what grew into the package above.
