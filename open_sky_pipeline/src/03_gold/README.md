# 03_gold: dimensional model

Star schema built from the standardized tables.

## Dimensions

| Table | Natural key | Notes |
|---|---|---|
| `dim_aircraft` | `icao24` | `origin_country`, `category`. SCD Type 1 (move to Type 2 only if you need category history). |
| `dim_airport` | ICAO code | API gives codes only; enrich name, city and coordinates from an external reference if needed. |
| `dim_date` | `date_key` (yyyyMMdd) | Generated calendar. |
| `dim_time_of_day` | `time_key` (hhmm) | Hour, minute, day part. |
| `dim_country` | country name | Inferred from the ICAO address. |
| `dim_position_source` | code 0-3 | Static lookup. |
| `dim_aircraft_category` | code 0-20 | Static lookup. |
| `dim_geo_cell` | H3 cell id | Computed with `h3_longlatash3(lon, lat, resolution)`; resolution about 4-5 for regional views. |

Every dimension contains an unknown member with surrogate key `-1`.
Surrogate keys use `GENERATED ALWAYS AS IDENTITY` or a deterministic hash such as `xxhash64(natural_key)`.

## Facts

### `fact_aircraft_state`

- Grain: one aircraft observation.
- Foreign keys: `aircraft_key`, `date_key`, `time_key`, `country_key`, `geo_cell_key`, `position_source_key`, `category_key`.
- Measures: `baro_altitude_m`, `geo_altitude_m`, `velocity_ms`, `vertical_rate_ms`, `true_track`.
- Flags: `on_ground`.
- Degenerate attributes: `squawk`, `callsign`.

### `fact_flight`

- Grain: one flight.
- Foreign keys: `aircraft_key`, `departure_airport_key`, `arrival_airport_key`, `departure_date_key`, `arrival_date_key`.
- Measures: `duration_min`, `departure_horiz_distance_m`, `arrival_horiz_distance_m`, candidate counts.
- Degenerate attribute: `callsign`.
- `dim_airport` is a role-playing dimension (departure and arrival).

## Aggregates

| Table | Content |
|---|---|
| `agg_airport_daily` | Arrivals, departures and average duration per airport per day |
| `agg_traffic_hourly` | Aircraft count per geo cell, country and category per hour |

## Load order

1. Static dimensions and unknown members
2. `dim_aircraft`, `dim_airport`, `dim_geo_cell` (`MERGE`)
3. Facts: join std tables to dimensions for surrogate keys; unmatched rows map to `-1`
4. Aggregates

## Rules

- Facts never store natural keys in place of surrogate keys (except degenerate attributes).
- Run `OPTIMIZE` daily; fact tables use liquid clustering (`(date_key, aircraft_key)` style).
- Run referential integrity checks after each load (no fact row without a matching dimension row).
