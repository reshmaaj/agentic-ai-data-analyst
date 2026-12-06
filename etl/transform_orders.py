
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
    print("Starting orders transformation...")

    with engine.begin() as connection:

        # Recreate staging table safely if the script is run again
        connection.execute(text("""
            DROP TABLE IF EXISTS staging.orders;
        """))

        connection.execute(text("""
            
            CREATE TABLE staging.orders AS
            SELECT
                order_id,
                customer_id,
                order_status,
                order_purchase_timestamp::timestamp AS order_purchase_timestamp,
                order_approved_at::timestamp AS order_approved_at,
                order_delivered_carrier_date::timestamp AS order_delivered_carrier_date,
                order_delivered_customer_date::timestamp AS order_delivered_customer_date,
                order_estimated_delivery_date::timestamp AS order_estimated_delivery_date
            FROM raw.orders;
            """))

        raw_count = connection.execute(text(
            "SELECT COUNT(*) FROM raw.orders;"
        )).scalar()

        staging_count = connection.execute(text(
            "SELECT COUNT(*) FROM staging.orders;"
        )).scalar()

        unique_count = connection.execute(text("""
            SELECT COUNT(DISTINCT order_id)
            FROM staging.orders;
        """)).scalar()

    print(f"Raw orders: {raw_count:,}")
    print(f"Staging orders: {staging_count:,}")
    print(f"Unique order IDs: {unique_count:,}")

    print("Orders transformation completed!")

except Exception as error:
    print("Transformation failed!")
    print(error)
    raise

finally:
    engine.dispose()
