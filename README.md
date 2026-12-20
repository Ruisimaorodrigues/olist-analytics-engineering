# Olist Analytics Engineering

An end-to-end analytics engineering project built on the Brazilian e-commerce dataset from Olist. 
Transforms raw transactional data into a dimensional model ready for business intelligence, using dbt, DuckDB and Power BI.

## Architecture

![Architecture Diagram](docs/olist_data_model.png)

## Data Model

The project follows Kimball dimensional modeling. The diagram above is the target model; the marts currently implemented are:

**Fact tables:**
- `fct_orders` - one row per delivered order. Includes delivery performance metrics.
- `fct_order_items` - one row per item within an order. Enables revenue analysis by product, category and seller.
- `fct_reviews` - one row per customer review. Enables satisfaction analysis.

**Dimensions:**
- `dim_customers` - customer attributes. Location changes are tracked as SCD Type 2 in the `snap_dim_customers` snapshot.
- `dim_products` - product catalogue with category translations (PT to EN).
- `dim_sellers` - seller location data.
- `dim_geolocation` - zip code level coordinates.

Not yet built: `fct_payments` and `dim_date`.

Documentation and lineage: https://ruisimaorodrigues.github.io/olist-analytics-engineering/dbt/

## Key Metrics

| Metric | Definition |
|--------|------------|
| Total Revenue | Sum of payment_value for delivered orders (BRL) |
| Total Orders | Count of unique delivered orders |
| Avg Days to Deliver | Calendar days between purchase and delivery |
| On-Time Delivery Rate | % of orders delivered on or before estimated date |
| Avg Review Score | Average customer score (1–5) |

Full metric definitions and assumptions: [metric_definitions.md](transform/metric_definitions.md)

## Dashboard

![Power BI Dashboard](docs/dashboard_screenshot.png)

## How to Run

**1. Install dependencies:**
```bash
pip install dbt-core dbt-duckdb duckdb
```

**2. Load raw data:**
```bash
python extract/load_olist.py
Note: the staging models currently read the CSVs from a local path, which must be adjusted in models/staging.
```

**3. Build dbt models:**
```bash
cd transform
dbt deps
dbt build
```

## Project Structure

```
olist-analytics-engineering/
├── extract/                 # Python extraction scripts
│   └── load_olist.py        # Idempotent CSV loader
├── transform/               # dbt project
│   ├── models/
│   │   ├── staging/         # Raw data cleaning and renaming
│   │   ├── intermediate/    # Joins and business logic
│   │   └── marts/           # Fact tables and dimensions
│   ├── snapshots/           # SCD Type 2 (snap_dim_customers)
│   ├── tests/               # Data reconciliation tests
│   └── macros/              # Reusable SQL macros
├── docs/                    # Diagrams, screenshots and dbt docs
└── .github/workflows/       # CI pipeline
```


## Data Quality

41 automated data tests, all passing:
- Primary key uniqueness and not-null constraints on staging, intermediate and mart models
- Accepted values on order status
- Custom `positive_values` test for prices and payment values
- Revenue reconciliation between the marts and the staging layer

## CI/CD

GitHub Actions validates the dbt project (dbt deps and dbt parse) on every pull request and on push to main. The full dbt build runs locally, because the Olist CSVs are not stored in the repo.

## Orchestration

The pipeline runs as an Apache Airflow DAG (`airflow/dags/olist_pipeline.py`): extract raw CSVs into DuckDB, then `dbt deps`, `dbt run`, `dbt snapshot` and `dbt test`. Each task has 2 retries and a failure callback. Airflow runs in Docker (LocalExecutor, dbt in its own virtualenv inside the image).

![Airflow DAG](docs/airflow_dag.png)

To run it locally, set `OLIST_DATA_HOST_DIR` in `airflow/.env` to the folder with the Olist CSVs, then from the `airflow` folder:

    docker compose build
    docker compose up airflow-init
    docker compose up -d

The UI is at http://localhost:8080 (user and password: `airflow`).


## Dataset

[Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) - 100K orders from 2016 to 2018 across multiple Brazilian marketplaces.
