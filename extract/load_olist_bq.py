import os
import sys
from pathlib import Path

from google.cloud import bigquery

PROJECT = os.environ.get("GCP_PROJECT", "olist-analytics-518318")
DATASET = os.environ.get("BQ_RAW_DATASET", "olist_raw")
LOCATION = "EU"
DATA_DIR = Path(os.environ.get("OLIST_DATA_DIR", "data"))

TABLES = {
    "raw_orders": "olist_orders_dataset.csv",
    "raw_order_items": "olist_order_items_dataset.csv",
    "raw_customers": "olist_customers_dataset.csv",
    "raw_products": "olist_products_dataset.csv",
    "raw_sellers": "olist_sellers_dataset.csv",
    "raw_payments": "olist_order_payments_dataset.csv",
    "raw_reviews": "olist_order_reviews_dataset.csv",
    "raw_geolocation": "olist_geolocation_dataset.csv",
    "raw_category_translation": "product_category_name_translation.csv",
}

SCHEMAS = {
    "raw_category_translation": [
        bigquery.SchemaField("product_category_name", "STRING"),
        bigquery.SchemaField("product_category_name_english", "STRING"),
    ],
}

def main():
    client = bigquery.Client(project=PROJECT)

    dataset = bigquery.Dataset(f"{PROJECT}.{DATASET}")
    dataset.location = LOCATION
    client.create_dataset(dataset, exists_ok=True)

    total = 0
    for table, filename in TABLES.items():
        path = DATA_DIR / filename
        if not path.exists():
            sys.exit(f"Missing file: {path}")

        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            allow_quoted_newlines=True,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        if table in SCHEMAS:
            job_config.schema = SCHEMAS[table]
        else:
            job_config.autodetect = True
        table_id = f"{PROJECT}.{DATASET}.{table}"
        with open(path, "rb") as f:
            job = client.load_table_from_file(f, table_id, job_config=job_config)
        job.result()

        rows = client.get_table(table_id).num_rows
        total += rows
        print(f"{table}: {rows:,} rows")

    print(f"Total: {total:,} rows")


if __name__ == "__main__":
    main()