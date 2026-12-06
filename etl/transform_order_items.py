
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
    print("Starting order items transformation...")

    with engine.begin() as connection:

        connection.execute(text("""
            DROP TABLE IF EXISTS staging.order_items;
        """))

        connection.execute(text("""
            CREATE TABLE staging.order_items AS
            SELECT
                order_id,
                order_item_id,
                product_id,
                seller_id,
                shipping_limit_date,
                price,
                freight_value
            FROM raw.order_items;
        """))

        raw_count = connection.execute(text(
            "SELECT COUNT(*) FROM raw.order_items;"
        )).scalar()

        staging_count = connection.execute(text(
            "SELECT COUNT(*) FROM staging.order_items;"
        )).scalar()

        unique_count = connection.execute(text("""
            SELECT COUNT(DISTINCT (order_id, order_item_id))
            FROM staging.order_items;
        """)).scalar()

    print(f"Raw order items: {raw_count:,}")
    print(f"Staging order items: {staging_count:,}")
    print(f"Unique order items: {unique_count:,}")
    print("Order items transformation completed!")

except Exception as error:
    print("Transformation failed!")
    print(error)
    raise

finally:
    engine.dispose()
