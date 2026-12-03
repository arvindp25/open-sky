# 02_std: standardized layer

Flattens, types, validates and deduplicates raw data.

## Tables

### `std.state_vector`

- Grain: one aircraft observation.
- Natural key: `icao24` + `time_position`.
- Clustering: `(observation_date, icao24)`.

Transformations:

1. Explode `states` and map array index 0-17 to the documented column names. Array elements are mixed types, so Spark often infers strings; cast explicitly.
2. Convert `time_position` and `last_contact` from epoch seconds to timestamps.
3. Cast coordinates, altitudes, velocity, track and vertical rate to `double`; `on_ground` and `spi` to `boolean`.
4. Trim and uppercase `callsign`; convert empty strings to null.
5. Derive `velocity_kmh`, `baro_altitude_ft`, `snapshot_ts`, `observation_date`.
6. Decode `position_source` (0 ADS-B, 1 ASTERIX, 2 MLAT, 3 FLARM) and `category` (0-20).
7. Drop rows with no position. Flag out-of-range values rather than silently deleting them.
8. Deduplicate on the natural key, keeping the latest `_ingest_ts`, and `MERGE` into the table.

### `std.flight`

- Grain: one flight.
- Natural key: `icao24` + `first_seen` + `last_seen`.

Transformations:

1. Rename fields to snake_case (departure/arrival airport, distances, candidate counts).
2. Convert epoch seconds to timestamps and uppercase airport codes.
3. Derive `flight_duration_min`.
4. Keep flights with a null arrival or departure airport and mark them.
5. Deduplicate (the same flight can come back from both endpoints) and `MERGE`.

## Data quality checks

- Latitude within +/-90, longitude within +/-180
- `icao24` matches a 6-character hex pattern
- `last_contact` is not earlier than `time_position`
- Null rate and duplicate rate under thresholds

Results are written to `ops.dq_results`. Critical failures fail the task.

## Rules

- Incremental processing: read only new raw data using `_ingest_ts` or a watermark in `ops`.
- All writes are idempotent (`MERGE`, not blind append).
