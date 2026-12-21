\# Decision log



Short notes on choices made along the way, and why.



\## Warehouse: BigQuery added alongside DuckDB



The project now runs on BigQuery as well as DuckDB. Both targets stay in `profiles.yml` for now: `dev`/`prod` (DuckDB) and `bq\_dev`/`bq\_prod` (BigQuery). Datasets are in the EU location, which cannot be changed after creation.



\## Authentication: no service account keys



The organisation policy `iam.disableServiceAccountKeyCreation` is enforced by default on new Google Cloud organisations. Rather than disabling it, local development uses application default credentials (`gcloud auth application-default login`) and CI will use Workload Identity Federation. No long-lived keys exist.



\## Cost guardrails



A budget alert is set on the billing account, and each BigQuery target has `maximum\_bytes\_billed` (10 GB per query), so a bad query is rejected instead of billed. The whole Olist dataset is a few hundred MB. A full `dbt build` bills about 800 MB over 64 queries.



\## Raw loading: explicit schema for all-string tables



BigQuery's schema autodetect cannot tell a header from data when every column is text, so `product\_category\_name\_translation.csv` loaded with columns named `string\_field\_0` and `string\_field\_1`. The loader now defines that table's schema explicitly and uses autodetect only for the rest. Loads use `WRITE\_TRUNCATE`, so the script is idempotent.



\## SQL dialect differences



\- DuckDB `column::type` casts are not valid in BigQuery. Staging models use ANSI `cast(column as type)`, which works in both.

\- `datediff` is not a BigQuery function. The shared macro `days\_between` now delegates to `dbt.datediff`, which generates the right SQL per adapter, so models stay unchanged and portable.

\- The `sources.yml` schema depends on the target: `raw` on DuckDB, `olist\_raw` on BigQuery.

