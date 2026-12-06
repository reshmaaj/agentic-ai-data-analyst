
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(database_url)

try:
    print("Starting customers transformation...")

    with engine.begin() as connection:

        connection.execute(text("""
            DROP TABLE IF EXISTS staging.customers;
        """))

        connection.execute(text("""
            CREATE TABLE staging.customers AS
            SELECT
                customer_id,
                customer_unique_id,
                customer_zip_code_prefix,
                TRIM(customer_city) AS customer_city,
                UPPER(TRIM(customer_state)) AS customer_state
            FROM raw.customers;
        """))

        raw_count = connection.execute(text(
            "SELECT COUNT(*) FROM raw.customers;"
        )).scalar()

        staging_count = connection.execute(text(
            "SELECT COUNT(*) FROM staging.customers;"
        )).scalar()

        unique_count = connection.execute(text("""
            SELECT COUNT(DISTINCT customer_id)
            FROM staging.customers;
        """)).scalar()

    print(f"Raw customers: {raw_count:,}")
    print(f"Staging customers: {staging_count:,}")
    print(f"Unique customer IDs: {unique_count:,}")
    print("Customers transformation completed!")

except Exception as error:
    print("Transformation failed!")
    print(error)
    raise

finally:
    engine.dispose()
