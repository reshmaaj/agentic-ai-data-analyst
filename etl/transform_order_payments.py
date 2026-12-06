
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
    print("Starting order payments transformation...")

    with engine.begin() as connection:

        connection.execute(text("""
            DROP TABLE IF EXISTS staging.order_payments;
        """))

        connection.execute(text("""
            CREATE TABLE staging.order_payments AS
            SELECT
                order_id,
                payment_sequential,
                payment_type,
                payment_installments,
                payment_value
            FROM raw.order_payments;
        """))

        raw_count = connection.execute(text(
            "SELECT COUNT(*) FROM raw.order_payments;"
        )).scalar()

        staging_count = connection.execute(text(
            "SELECT COUNT(*) FROM staging.order_payments;"
        )).scalar()

    print(f"Raw payment records: {raw_count:,}")
    print(f"Staging payment records: {staging_count:,}")
    print("Order payments transformation completed!")

except Exception as error:
    print("Transformation failed!")
    print(error)
    raise

finally:
    engine.dispose()
