
from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# PostgreSQL connection
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(database_url)

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_DIR / "data" / "raw"

# CSV filename : PostgreSQL table name
DATASETS = {
    "olist_customers_dataset.csv": "customers",
    "olist_geolocation_dataset.csv": "geolocation",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "product_category_name_translation.csv": "category_translation",
}

try:
    for filename, table_name in DATASETS.items():

        csv_path = RAW_DATA_DIR / filename

        print(f"\nLoading: {filename}")

        df = pd.read_csv(csv_path, low_memory=False)

        print(f"Rows extracted: {len(df):,}")

        df.to_sql(
            name=table_name,
            con=engine,
            schema="raw",
            if_exists="replace",
            index=False,
            chunksize=10000,
            method="multi"
        )

        print(f"Loaded into raw.{table_name}")

    print("\nAll datasets loaded successfully!")

except Exception as error:
    print(f"\nETL loading failed: {error}")
    raise

finally:
    engine.dispose()
