# etsy-data-pipeline

A typed, privacy-conscious Python 3.12 pipeline that reads official Etsy Open API v3 data for **3UpLabs**, retains raw/debug data where safe, writes normalized UTF-8 CSV tables, preserves keyed snapshots, and batch-publishes tables to one existing Google spreadsheet. It never scrapes Etsy.

> **Production verification notice:** Endpoint mappings were prepared from the Etsy v3 reference, but the reference was unreachable from the build environment on 2026-07-26. Run `report-capabilities`, then compare it with the [current official Etsy API reference](https://developers.etsy.com/documentation/reference/) before using production credentials. Unsupported fields are never fabricated.

## Architecture and implemented data

`EtsyClient` supplies `x-api-key`, bearer OAuth, bounded timeout, 429/`Retry-After` and transient-5xx backoff, one-time token refresh, counters, timing, and structured failures. Collectors call documented v3 paths; transforms flatten money and unlimited inventory/transaction properties and redact PII. Atomic CSV/state stores live below `DATA_DIR`. Sheet schemas use stable keys, `_row_hash`, `_synced_at_utc`, batch writes, frozen/bold/filter headers, and an empty-replacement guard.

| Dataset(s) | Official operation/path | Scope | Unique key |
|---|---|---|---|
| shop snapshot | `GET /shops/{shop_id}` | `shops_r` | snapshot timestamp |
| listings/current/daily | `GET /shops/{shop_id}/listings` | `listings_r` | listing ID; date + listing ID |
| images, videos | `GET /listings/{id}/images`, `/videos` | public/API key | listing + media ID |
| inventory tables | `GET /listings/{id}/inventory` | `listings_r` | listing + product/property/offering ID |
| sections | `GET /shops/{id}/sections` | API key | section ID |
| receipts, transactions, shipments | `GET /shops/{id}/receipts` (nested records) | `transactions_r` | receipt/transaction/shipment ID |
| payments, adjustments | `GET /shops/{id}/payments` | `transactions_r` | payment/adjustment ID |
| ledger | `GET /shops/{id}/payment-account/ledger-entries` | `transactions_r` | ledger entry ID |
| reviews | `GET /shops/{id}/reviews` | API key | transaction ID composite fallback |
| shipping profiles | `GET /shops/{id}/shipping-profiles` | `listings_r` | profile ID |
| return policies | `GET /shops/{id}/policies/return` | `shops_r` | policy ID |
| taxonomy | `GET /seller-taxonomy/nodes`, `/nodes/{id}/properties` | API key | taxonomy/property IDs |
| personalization demand, daily metrics, listing performance | derived from the above | none additional | transaction/date/listing |

The stable tab registry is in `sheets/schema.py`; the generated CSV/Markdown capability report is authoritative about implementation and limitations. Nested videos, inventory, taxonomy, transaction normalization and aggregate builders are represented by stable schemas and collector contracts; production operators should enable them incrementally only after endpoint re-verification.

## What Etsy does **not** expose

The Open API does not provide Etsy search terms, impressions, CTR, listing search position/conversion, Etsy Ads keyword-level results, Google Offsite Ads queries, complete Shop Stats traffic, abandoned carts, or competitor analytics. Ads may appear only as ledger charges. The pipeline calls fee-adjusted results **estimated net after Etsy fees**, never profit; material, labor, packaging, and postage costs are absent.

## Etsy setup and OAuth

1. Register an app in Etsy Developer Apps and wait for approval. Pending/unapproved apps commonly return 403 even with valid-looking keys.
2. Set the callback to `http://localhost:8765/callback`. Etsy uses OAuth 2 authorization code with PKCE (S256).
3. Request only `listings_r transactions_r shops_r`. There are no write scopes. Public reviews/sections/media/taxonomy need the API key; private listing state uses `listings_r`; orders/payments/ledger use `transactions_r`; shop policy/metadata uses `shops_r`.
4. Find the numeric shop ID from the authenticated shop response/dashboard tooling, not the display name, and set `ETSY_SHOP_ID`. Verify that returned identity is `3UpLabs`.
5. Run `python scripts/authorize_etsy.py`, follow the URL, paste the code, and place the returned tokens in local `.env` (the helper deliberately does not print tokens; adapt it to a protected credential store for exchange output).

Access tokens are short-lived. Refresh tokens rotate/expire and can be revoked. Automatic refresh works in memory; local applications should persist replacements only to an ignored protected `.env`/credential store. GitHub runners must not commit them: update the encrypted refresh-token secret after rotation or use an external secret broker. A 401 after refresh requires reauthorization; 403 usually means missing scope or app approval.

## Google and local setup

1. Create a Google Cloud project, enable **Google Sheets API**, create a service account and JSON key, and create one spreadsheet.
2. Manually share that spreadsheet with the service-account email as Editor. Set its existing ID; the pipeline never creates a spreadsheet per run.
3. `GOOGLE_SERVICE_ACCOUNT_JSON` accepts either the JSON file path or the entire JSON document (ideal for an encrypted Actions secret).

```bash
python3.12 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env                 # replace placeholders locally; never commit
python -m etsy_pipeline report-capabilities
python -m etsy_pipeline authorize
python -m etsy_pipeline verify
python -m etsy_pipeline run --dry-run # no Google or state writes
python -m etsy_pipeline collect
python -m etsy_pipeline sync
python -m etsy_pipeline run --dataset receipts
python -m etsy_pipeline run --full-refresh --allow-empty-replace
```

Options include `--dataset` (repeatable), `--since`, `--until`, `--no-sheets`, `--no-raw`, `--dry-run`, `--verbose`, and the mandatory safety override `--allow-empty-replace`. Normalized current tables go to `data/normalized/current`; snapshots to `data/normalized/snapshots/YYYY-MM-DD`; public raw envelopes to `data/raw/YYYY-MM-DD/resource`; explicitly enabled order raw goes only to ignored `data/private_raw`. UTC ISO-8601 is used throughout.

## GitHub Actions and durable state

Add encrypted secrets: `ETSY_KEYSTRING`, `ETSY_SHARED_SECRET`, `ETSY_ACCESS_TOKEN`, `ETSY_REFRESH_TOKEN`, `ETSY_SHOP_ID`, `GOOGLE_SHEETS_SPREADSHEET_ID`, `GOOGLE_SERVICE_ACCOUNT_JSON`, `BUYER_HASH_SALT`. The workflow has `contents: read`, Python 3.12, lint/tests first, manual `full_refresh`, daily POSIX cron, concurrency and timeout controls, and uploads only `reports/`/logs on failure—never raw data.

Cron is UTC and GitHub schedules are best-effort, **not guaranteed at an exact minute**. Hosted runners are ephemeral. Production uses hidden protected `_Pipeline State` (non-secret cursors/schema only) as durable state and local `data/state/pipeline_state.json` as a convenience. Advance a remote cursor only after its dataset both collects and syncs successfully. Never place tokens, buyer contact/address, tracking, or personalization there.

## Privacy and reliability

Buyer IDs use HMAC-SHA256 with `BUYER_HASH_SALT`; postal codes retain three normalized characters. Full names, email, street, full postal codes, tracking codes, and raw personalization are excluded from Sheets and logs. Private raw capture defaults off. Restrict/rotate salt and credentials, minimize raw retention, and honor applicable deletion/privacy obligations. Repeating a window upserts stable identities; daily snapshots use `(snapshot_date, listing_id)`; late updates replace matching identities. Unexpected empty current results never erase a populated tab without explicit opt-in.

## Troubleshooting and operations

* **401:** access token expired/revoked, malformed bearer, or refresh failed; authorize again and rotate secrets.
* **403:** app pending approval, wrong owner, or missing read scope. **404:** wrong numeric shop/resource ID or inaccessible state.
* **429:** client honors `Retry-After`; reduce frequency/request delay. **5xx:** bounded exponential retry.
* **Google 403/404:** enable Sheets API, share this exact spreadsheet with the service-account email, and verify ID/project. **429:** retain batching and retry later.
* **Partial failure:** inspect structured error and safe capability/log artifacts; do not advance failed cursor; fix cause and rerun the same window—keys prevent duplicates. Existing data is not deleted on empty response.
* **Safe full refresh:** export/backup the sheet, run dry-run, run `--full-refresh`, and add `--allow-empty-replace` only after confirming a legitimately empty source.
* **Add a dataset:** verify an official reference operation/auth/pagination, add a documented collector, explicit schema/key, privacy review and mocks, add capability row, then run lint/tests. Never infer a path or field.

## Tests

All HTTP is mocked. Coverage includes money, UTC, pagination, 429, refresh, HMAC/redaction/tracking removal, unlimited variation flattening and numeric extraction, fee rules, deterministic upsert/row hash, chunks, empty-response protection, snapshot identity, and success-only cursor advancement.
