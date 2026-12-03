# common

Shared helpers used by every layer.

| Module | Responsibility |
|---|---|
| `config.py` | Catalog and schema names, Volume paths, bounding box, airport list, polling settings. Reads secrets via `dbutils.secrets`. |
| `api_client.py` | `TokenManager` and a `get()` wrapper around the OpenSky API. |
| `dq.py` | Reusable data quality rules and a function that writes results to `ops.dq_results`. |
| `audit.py` | Writes run metadata (rows loaded, status, credits remaining) to `ops.ingestion_audit`. |

## API client behavior

- Refreshes the OAuth2 token about 30 seconds before it expires.
- `401`: refresh the token and retry once.
- `429`: sleep for `X-Rate-Limit-Retry-After-Seconds`, then retry.
- `404` from `/flights/*`: treated as "no flights" and returns an empty result.
- `5xx` and timeouts: retry with exponential backoff.
- Logs `X-Rate-Limit-Remaining` on every call.

## Rules

- Never hard-code credentials. Use the `opensky` secret scope.
- Keep layer-specific logic out of this folder.
