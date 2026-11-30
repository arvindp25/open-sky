# 01_raw: ingestion layer

Pulls data from the OpenSky API and lands it untouched, then loads it into raw Delta tables.

## Flow

```
API  ->  /Volumes/opensky/raw/landing/...  (JSON)  ->  Auto Loader  ->  opensky.raw.*
```

## Notebooks / scripts

| File | Purpose |
|---|---|
| `ingest_states.py` | Calls `/states/all?extended=1` and writes the JSON response to the landing Volume. |
| `ingest_flights.py` | Loops over the configured airports and calls `/flights/arrival` and `/flights/departure` for the previous day. |
| `load_raw_states.py` | Auto Loader into `raw.states_raw`. |
| `load_raw_flights.py` | Auto Loader into `raw.flights_raw`. |

## Landing paths

```
/Volumes/opensky/raw/landing/states/dt=YYYY-MM-DD/<snapshot_epoch>.json
/Volumes/opensky/raw/landing/flights/arrival/airport=<ICAO>/dt=YYYY-MM-DD/<begin>_<end>.json
/Volumes/opensky/raw/landing/flights/departure/airport=<ICAO>/dt=YYYY-MM-DD/<begin>_<end>.json
```

Files are named by snapshot time or query window, so a re-run overwrites instead of duplicating.

## Raw tables

| Table | Content |
|---|---|
| `raw.states_raw` | `time` and the `states` array exactly as returned, plus metadata |
| `raw.flights_raw` | Flight records as returned, plus metadata |

Metadata columns added to every raw table: `_ingest_ts`, `_source_file`, `_batch_id`.

## Rules

- No cleaning, casting or filtering here. Raw is the replayable source of truth.
- Auto Loader runs with `trigger(availableNow=True)` and its own checkpoint per table.
- Every run writes a row to `ops.ingestion_audit`.
- Flights are only available for the previous day or earlier, and each request window is limited to 2 days. Use 1-day windows.
- Verify the flight record field names against a real response before building the std schema.
