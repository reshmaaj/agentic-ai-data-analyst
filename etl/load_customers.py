
from pathlib import Path
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# Create PostgreSQL connection
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(database_url)

# Locate the customer CSV
project_dir = Path(__file__).resolve().parent.parent
csv_path = project_dir / "data" / "raw" / "olist_customers_dataset.csv"

try:
    print("Reading customer CSV...")

    df = pd.read_csv(csv_path)

    print(f"Records read: {len(df):,}")

    print("Loading data into PostgreSQL...")

    df.to_sql(
        name="customers",
        con=engine,
        schema="raw",
        if_exists="replace",
        index=False,
        chunksize=5000
    )

    print("Customer data loaded successfully!")
    print(f"Records loaded: {len(df):,}")
    print("Target table: raw.customers")

except Exception as error:
    print("ETL loading failed!")
    print(error)

finally:
    engine.dispose()
