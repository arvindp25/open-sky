# tests

## What to test

| Area | Test |
|---|---|
| Flatten logic | Small saved JSON samples of `/states/all` produce the expected typed columns |
| Casting | Mixed-type arrays and nulls cast correctly |
| Deduplication | Duplicate `(icao24, time_position)` rows keep the latest record |
| DQ rules | Bad coordinates, malformed `icao24`, and timestamp ordering are flagged |
| Surrogate keys | Unknown members resolve to `-1`; keys are stable across re-runs |
| API client | Token refresh, `401` retry, `429` wait, `404` handling (mock responses) |

## Integration test

Run the full pipeline against one saved day of sample data in a dev catalog and assert:

- Row counts match between layers (after expected filtering)
- No fact row has an unmatched dimension key
- Re-running the pipeline produces no duplicates

## Running

```bash
pytest tests/ -v
```

Integration tests should run in the `dev` bundle target, never `prod`.
