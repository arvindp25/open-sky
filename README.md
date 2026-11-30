# OpenSky Flight Data Lakehouse (Databricks)

A medallion-style data pipeline that pulls live and historical flight data from the
[OpenSky REST API](https://openskynetwork.github.io/opensky-api/rest.html) into Delta Lake on Databricks,
cleans it, and models it as a star schema for analytics.

```
OpenSky REST API
      |
      v
Landing Volume (raw JSON files)
      |   Auto Loader
      v
RAW   (opensky.raw)   - untouched payloads + ingestion metadata
      |
      v
STD   (opensky.std)   - flattened, typed, deduplicated, validated
      |
      v
GOLD  (opensky.gold)  - dimensions, facts, aggregates (star schema)
      |
      v
SQL views / dashboards
```

## Data sources

| Endpoint | Used for | Frequency | Notes |
|---|---|---|---|
| `GET /states/all?extended=1` | Live aircraft state vectors | Every 2-5 min | Optional bounding box (`lamin`, `lomin`, `lamax`, `lomax`) |
| `GET /flights/arrival` | Arrivals per airport | Daily | Previous day only (nightly batch) |
| `GET /flights/departure` | Departures per airport | Daily | Previous day only (nightly batch) |

### API limits that shape the design

- Auth is OAuth2 client credentials only. Tokens expire after 30 minutes.
- Credits are tracked in separate buckets for `/states`, `/flights` and `/tracks`.
- Standard account quota is 4,000 credits per day per bucket.
- A global `/states/all` call costs 4 credits; a bounding box of 25 sq deg or less costs 1.
- State vectors are only available up to 1 hour in the past, so history must be collected by this pipeline.
- `429` responses include `X-Rate-Limit-Retry-After-Seconds`.

## Unity Catalog layout

| Schema | Purpose |
|---|---|
| `opensky.raw` | Raw Delta tables and the `landing` Volume |
| `opensky.std` | Standardized (silver) tables |
| `opensky.gold` | Dimensional model and aggregates |
| `opensky.ops` | Audit log, watermarks, data quality results |

## Repository layout

```
opensky-flight-lakehouse/
├── databricks.yml        # Databricks Asset Bundle: jobs, targets
├── src/
│   ├── common/           # config, API client, DQ helpers, audit logging
│   ├── 01_raw/           # API extraction + Auto Loader into raw tables
│   ├── 02_std/           # cleaning and standardization
│   └── 03_gold/          # dimensions, facts, aggregates
├── tests/                # unit and integration tests
└── README.md
```

Each folder has its own README with details.

## Prerequisites

- Databricks workspace with Unity Catalog
- Databricks CLI (for Asset Bundles)
- An OpenSky account with an API client (`client_id`, `client_secret`) from the account page
- Compute with outbound access to `opensky-network.org` and `auth.opensky-network.org`

## Setup

1. Create the catalog, schemas and Volume:

   ```sql
   CREATE CATALOG IF NOT EXISTS opensky;
   CREATE SCHEMA IF NOT EXISTS opensky.raw;
   CREATE SCHEMA IF NOT EXISTS opensky.std;
   CREATE SCHEMA IF NOT EXISTS opensky.gold;
   CREATE SCHEMA IF NOT EXISTS opensky.ops;
   CREATE VOLUME IF NOT EXISTS opensky.raw.landing;
   ```

2. Store credentials in a secret scope:

   ```bash
   databricks secrets create-scope opensky
   databricks secrets put-secret opensky client_id
   databricks secrets put-secret opensky client_secret
   ```

3. Review `src/common/config.py` (catalog name, bounding box, airport list, polling interval).

4. Deploy and run:

   ```bash
   databricks bundle deploy -t dev
   databricks bundle run states_pipeline -t dev
   databricks bundle run daily_pipeline -t dev
   ```

## Jobs

| Job | Schedule | Tasks |
|---|---|---|
| `states_pipeline` | Every 2-5 min | `ingest_states` -> `load_raw_states` -> `std_states` |
| `daily_pipeline` | Daily, about 03:00 UTC | `ingest_flights` -> `load_raw_flights` -> `std_flights` -> dimensions -> facts -> aggregates -> `dq_checks` |

Both jobs have retries, timeouts and failure alerts configured in `databricks.yml`.

## Data model (gold)

Dimensions: `dim_aircraft`, `dim_airport`, `dim_date`, `dim_time_of_day`, `dim_country`,
`dim_position_source`, `dim_aircraft_category`, `dim_geo_cell`.

Facts: `fact_aircraft_state` (one aircraft observation), `fact_flight` (one flight).

Aggregates: `agg_airport_daily`, `agg_traffic_hourly`.

Every dimension has an unknown member (surrogate key `-1`) so facts never have broken foreign keys.

## Data quality

Checks run in the standardized and gold layers and write to `opensky.ops.dq_results`:
coordinate ranges, ICAO24 format, timestamp ordering, duplicate and null rates.
Critical failures fail the task; soft failures log a warning.

## Operations notes

- Ingestion is idempotent: landing files are named by snapshot time or query window.
- Run `OPTIMIZE` daily and `VACUUM` weekly on large tables.
- Landing files are kept for a limited retention window (default 30 days); Delta raw tables are the replayable history.
- Monitor `X-Rate-Limit-Remaining` (logged to `opensky.ops.ingestion_audit`) to avoid exhausting daily credits.

## Roadmap

- [ ] States ingestion end to end
- [ ] Standardized states
- [ ] Core dimensions and `fact_aircraft_state`
- [ ] Flights path and `fact_flight`
- [ ] Orchestration, alerts, dashboard
- [ ] Optional: enrich `dim_airport` from an external airport reference

## Acknowledgements

Data provided by [The OpenSky Network](https://opensky-network.org). Check their terms of use before redistributing data.
